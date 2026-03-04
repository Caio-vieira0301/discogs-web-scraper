from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import urllib.parse
import time
import json
import re

# Configuracao inicial do navegador
opcoes = Options()
opcoes.add_argument("--window-size=1920,1080")

print("Iniciando crawler de artistas e albuns")
navegador = webdriver.Chrome(options=opcoes)

# Lista de artistas para busca
lista_artistas = [
    "Snoop Dogg", "Tupac", "Notorious B.I.G.", "Eminem", "Nas", 
    "Jay-Z", "Dr. Dre", "Kendrick Lamar", "50 Cent", "Kanye West"
]

dados_finais = []

try:
    links_artistas = []
    
    print("\nResolva o captcha manualmente na janela do navegador caso seja exibido")
    navegador.get("https://www.discogs.com/search/")
    
    # Pausa a execucao ate que a pagina carregue
    input("Pressione ENTER apos o carregamento completo da pagina")

    print("\nLocalizando links dos artistas")
    
    for artista in lista_artistas:
        try:
            termo_url = urllib.parse.quote_plus(artista)
            # Filtra os resultados da busca por artistas
            navegador.get(f"https://www.discogs.com/search/?q={termo_url}&type=artist")
            
            wait = WebDriverWait(navegador, 5)
            seletor = "div[role='listitem'] a[href*='/artist/']"
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, seletor)))
            
            resultados = navegador.find_elements(By.CSS_SELECTOR, seletor)
            for res in resultados:
                link = res.get_attribute("href")
                if link and "/artist/" in link:
                    links_artistas.append(link)
                    print(f"Artista encontrado: {artista}")
                    break
        except:
            print(f"Erro ao buscar detalhes do artista: {artista}")

    print("\nIniciando extracao de detalhes e discografia")

    for i, link_artista in enumerate(links_artistas):
        print(f"\n[{i+1}/{len(links_artistas)}] Processando dados do artista")
        
        try:
            navegador.get(link_artista)
            time.sleep(2)
            
            # Extracao do nome do artista
            try:
                nome_publico = navegador.find_element(By.TAG_NAME, "h1").text.strip()
            except: 
                nome_publico = "Desconhecido"

            # Extracao de sites associados
            sites = []
            try:
                elementos = navegador.find_elements(By.XPATH, "//th[contains(., 'Sites')]/following-sibling::td//a")
                sites = [e.get_attribute("href") for e in elementos]
            except: 
                pass

            # Extracao de membros do grupo ou nome real
            membros = []
            try:
                element_grupo = navegador.find_elements(By.XPATH, "//th[contains(., 'Members')]/following-sibling::td//a")
                if element_grupo:
                    membros = [m.text.strip() for m in element_grupo if m.text.strip()]
                else:
                    el_real = navegador.find_element(By.XPATH, "//th[contains(., 'Real Name')]/following-sibling::td")
                    membros = [el_real.text.strip()]
            except: 
                pass

            print(f"Artista publico: {nome_publico}")

            # Processamento da lista de albuns
            print("Buscando albuns principais")
            
            links_albuns = []
            titulos_vistos = set() 

            try:
                # Rolagem da pagina para carregamento dos elementos dinamicos (lazy load)
                navegador.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3) 
                
                # Ajuste de rolagem para evitar sobreposicao do rodape
                navegador.execute_script("window.scrollTo(0, document.body.scrollHeight - 1000);")
                time.sleep(1)

                # Coleta das URLs dos albuns na tabela
                candidatos = navegador.find_elements(By.CSS_SELECTOR, "td a[href*='/master/'], td a[href*='/release/']")
                
                if not candidatos:
                    candidatos = navegador.find_elements(By.CSS_SELECTOR, "a[href*='/master/']")

                for cand in candidatos:
                    href = cand.get_attribute("href")
                    titulo = cand.text.strip()
                    
                    # Evita duplicatas, limites de quantidade e previne a coleta do link do proprio artista
                    if href and len(links_albuns) < 10:
                        if href not in links_albuns and titulo not in titulos_vistos and link_artista not in href:
                            links_albuns.append(href)
                            titulos_vistos.add(titulo)
                            print(f"Link capturado: {titulo[:30]}")
                    
                    if len(links_albuns) >= 10:
                        break
                        
                if not links_albuns:
                    print("Nenhum album encontrado apos a rolagem da pagina")

            except Exception as e:
                print(f"Erro ao listar a pagina de albuns: {e}")

            # Extracao de dados especificos de cada album encontrado
            lista_albuns_detalhes = []
            
            for url_album in links_albuns:
                try:
                    navegador.get(url_album)
                    time.sleep(1) 
                    
                    # Identificacao do ID do album a partir de sua URL
                    id_album = "N/A"
                    match = re.search(r'/(master|release)/(\d+)', url_album)
                    if match:
                        id_album = match.group(2)

                    # Extracao de metadados do album
                    nome_album = "N/A"
                    ano = "N/A"
                    gravadora = "N/A"
                    estilos = []

                    try: 
                        nome_album = navegador.find_element(By.TAG_NAME, "h1").text.strip()
                    except: 
                        pass
                    
                    try: 
                        ano_raw = navegador.find_element(By.XPATH, "//th[contains(., 'Year') or contains(., 'Released') or contains(., 'Ano')]/following-sibling::td").text.strip()
                        match_ano = re.search(r'\d{4}', ano_raw)
                        if match_ano: 
                            ano = match_ano.group(0)
                    except: 
                        pass

                    try: 
                        gravadora = navegador.find_element(By.XPATH, "//th[contains(., 'Label') or contains(., 'Gravadora')]/following-sibling::td//a").text.strip()
                    except: 
                        pass

                    try: 
                        els_estilo = navegador.find_elements(By.XPATH, "//th[contains(., 'Style') or contains(., 'Genre') or contains(., 'Estilo')]/following-sibling::td//a")
                        estilos = [e.text.strip() for e in els_estilo]
                    except: 
                        pass

                    # Extracao da lista de faixas musicais
                    faixas = []
                    try:
                        # Busca por linhas em tabelas de tracklist abrangendo diferentes formatacoes HTML
                        linhas = navegador.find_elements(By.CSS_SELECTOR, "tr[data-track-position], table[class*='tracklist'] tr")
                        
                        contador_faixa = 1
                        
                        for linha in linhas:
                            texto_completo = linha.text
                            
                            # Ignora linhas de secao sem conteudos de duracao, como titulos de disco
                            if not texto_completo.strip(): 
                                continue

                            nome_faixa = "Desconhecido"
                            duracao = "N/A"
                            
                            try:
                                el_nome = linha.find_element(By.CSS_SELECTOR, "td[class*='trackTitle'], span[class*='trackTitle']")
                                nome_faixa = el_nome.text.strip()
                            except:
                                nome_faixa = texto_completo.split("\n")[0]

                            try:
                                el_dur = linha.find_element(By.CSS_SELECTOR, "td[class*='duration'], span[class*='duration']")
                                duracao = el_dur.text.strip()
                            except: 
                                pass

                            if nome_faixa:
                                faixas.append({
                                    "numero_faixa": contador_faixa,
                                    "nome_faixa": nome_faixa,
                                    "duracao": duracao
                                })
                                contador_faixa += 1
                                
                    except Exception as e:
                        print(f"Erro ao processar as faixas do album: {e}")

                    # Estruturacao dos dados consolidados do album
                    album_obj = {
                        "id_album_discogs": id_album,
                        "nome_album": nome_album,
                        "ano_lancamento": ano,
                        "gravadora": gravadora,
                        "estilos": estilos,
                        "faixas": faixas
                    }
                    
                    lista_albuns_detalhes.append(album_obj)
                    print(f"Album processado: {nome_album} ({len(faixas)} faixas)")

                except Exception as e:
                    print(f"Erro na tentativa de acessar o album {url_album}: {e}")

            # Estruturacao do perfil final do artista com seus albuns
            dados_finais.append({
                "id_artista_coleta": i + 1,
                "genero": "Hip Hop",
                "nome": nome_publico,
                "membros_ou_realname": membros,
                "sites": sites,
                "albuns": lista_albuns_detalhes
            })

        except Exception as e:
            print(f"Erro durante o fluxo de coleta do artista: {e}")

    # Exportacao do resultado para arquivo jsonl
    print("\nSalvando arquivo resultado_discogs.jsonl")
    with open("resultado_discogs.jsonl", "w", encoding="utf-8") as f:
        for item in dados_finais:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    
    print("Processo finalizado com sucesso.")

except Exception as e:
    print(f"Falha na execucao geral do script: {e}")

finally:
    navegador.quit()