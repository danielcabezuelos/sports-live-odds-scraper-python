# ---------------------------------------------------------
# Scraper de eventos deportivos en directo
# Live sports events scraper
# Autor / Author: Daniel
#
# Descripción / Description:
#   Este script automatiza la navegación en una web deportiva
#   para extraer mercados y cuotas en tiempo real.
#   This script automates navigation on a sports website
#   to extract markets and live odds in real time.
#
#   Utiliza scroll dinámico para cargar elementos que solo
#   aparecen al desplazarse por la página.
#   It uses dynamic scrolling to load elements that only
#   appear when scrolling through the page.
# ---------------------------------------------------------

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge import service
import time
import re

jugadores = []
jugadores2 = []

if __name__ == "__main__":

    # ---------------------------------------------------------
    # CONFIGURACIÓN DEL NAVEGADOR / BROWSER CONFIGURATION
    # ---------------------------------------------------------
    options = webdriver.EdgeOptions()
    options.add_argument("start-maximized")  
    # Inicia el navegador maximizado / Start browser maximized

    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    # Oculta señales de automatización / Hide automation flags

    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument('--disable-blink-features=AutomationControlled')
    # Reduce detección anti-bot / Reduce anti-bot detection

    s = service.Service(r'C:\\msedgedriver.exe')
    browser = webdriver.Edge(service=s, options=options)

    # Abrimos la página de eventos en directo
    # Open the live sports events page
    browser.get('https://sports/betting/es-es/en-directo/futbol')
    time.sleep(5)  # Espera inicial / Initial wait

    # ---------------------------------------------------------
    # BUCLE PRINCIPAL DE SCRAPING / MAIN SCRAPING LOOP
    # ---------------------------------------------------------
    for x in range(300000):

        # Scroll inicial para cargar mercados dinámicos
        # Initial scroll to trigger dynamic content loading
        browser.execute_script("window.scrollTo(0,document.body.scrollHeight)")
        time.sleep(2)

        end_scroll_position = browser.execute_script("return document.body.scrollHeight") - 2450
        start_scroll_position = 150
        scroll_speed = 100

        # Archivo donde se guardan los partidos detectados
        # File where detected matches are stored
        with open("C:\\Users\\daniel\\Desktop\\swf\\apuestas\\partidoscacho3.txt", 'w') as fito:
            fito.write("Matches\n")

            # Intentamos localizar el bloque de partidos en directo
            # Try to locate the live matches container
            if len(browser.find_elements(By.XPATH, "//section[contains(@id,'in-play-now')]")) > 0:
                bloquepartidos = browser.find_element(By.XPATH, "//section[contains(@id,'in-play-now')]")

            elif len(browser.find_elements(By.XPATH, "//section[contains(@class,'event-container')]")) > 0:
                bloquepartidos = browser.find_element(By.XPATH, "//section[contains(@class,'event-container')]")

            # Extraemos los mercados principales
            # Extract main markets
            partidos = bloquepartidos.find_elements(By.XPATH, "//div[contains(@class,'markets-group-container')]")

            for intro in partidos:
                if len(intro.find_elements(By.XPATH, "//ul[contains(@class,'btmarket__content-margins')]")) > 0:
                    mercados = intro.find_elements(By.XPATH, ".//div[@class='btmarket']")

                    for mercado in mercados:
                        if len(mercado.find_elements(By.XPATH, ".//ul[contains(@class,'btmarket__content-margins')]")) > 0:
                            textopartido = mercado.find_element(By.XPATH, ".//ul[contains(@class,'btmarket__content-margins')]").text
                            fito.write(textopartido + "\n")

        # ---------------------------------------------------------
        # SCROLL PROFUNDO PARA CARGAR MÁS MERCADOS
        # DEEP SCROLL TO LOAD MORE MARKETS
        # ---------------------------------------------------------
        for x in range(1, 5):

            time.sleep(2)
            browser.execute_script("window.scrollTo(0,document.body.scrollHeight)")
            time.sleep(2)

            end_scroll_position = browser.execute_script("return document.body.scrollHeight") - 2450
            scroll_speed = 700

            # Desplazamos hacia abajo para activar carga dinámica
            # Scroll down to trigger dynamic loading
            browser.execute_script(f"window.scrollTo(0, {end_scroll_position})")

            # Recorremos hacia arriba para capturar mercados que aparecen al subir
            # Scroll upward to capture markets that load while moving up
            for position in range(end_scroll_position - 700, start_scroll_position, -scroll_speed):

                browser.execute_script(f"window.scrollTo(0, {position})")

                # Repetimos detección del bloque de partidos
                # Repeat detection of the matches container
                if len(browser.find_elements(By.XPATH, "//section[contains(@class,'event-container')]")) > 0:
                    bloquepartidos = browser.find_element(By.XPATH, "//section[contains(@class,'event-container')]")

                    partidos = bloquepartidos.find_elements(By.XPATH, "//div[contains(@class,'markets-group-container')]")

                    for intro in partidos:
                        mercados = intro.find_elements(By.XPATH, ".//div[@class='btmarket']")

                        for mercado in mercados:
                            try:
                                # Verificamos que existan selecciones
                                # Verify that selections exist
                                if len(mercado.find_elements(By.XPATH, ".//div[contains(@class,'btmarket__selection')]")) > 0:

                                    textopartido = mercado.find_element(By.XPATH, ".//ul[contains(@class,'btmarket__content-margins')]").text
                                    ruta_archivo = "C:\\Users\\daniel\\Desktop\\swf\\apuestas\\" + textopartido

                                    elecciones = mercado.find_elements(By.XPATH, ".//div[contains(@class,'btmarket__selection')]")

                                    # Guardamos cada selección del mercado
                                    # Save each market selection
                                    for salelec in elecciones:
                                        with open(ruta_archivo, "a") as file:
                                            nombre = salelec.find_element(By.XPATH, ".//button").get_attribute('data-name')
                                            cuotas = salelec.find_element(By.XPATH, ".//button").get_attribute('data-odds')
                                            idmercado = salelec.find_element(By.XPATH, ".//button").get_attribute('id')
                                            mercadoabso = salelec.find_element(By.XPATH, ".//button").get_attribute('data-market')

                                            file.write(
                                                cuotas + ";" +
                                                re.findall("\d+", idmercado)[0] + ";" +
                                                nombre + ";" +
                                                re.findall("\d+", mercadoabso)[0] + "\n"
                                            )

                            except Exception:
                                # Si algo falla, continuamos sin detener el scraping
                                # If something fails, continue without stopping the scraper
                                continue
