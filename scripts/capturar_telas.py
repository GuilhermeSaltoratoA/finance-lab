from pathlib import Path

from playwright.sync_api import sync_playwright


URL = (
    "https://finance-lab-rfjx9wml5vz2hstfv2ttpk"
    ".streamlit.app/"
)

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "assets" / "screenshots"

DESTINO.mkdir(parents=True, exist_ok=True)


def capturar(pagina, nome, instrucao):

    print("\n" + "=" * 50)
    print(instrucao)

    input("Pressione Enter para capturar...")

    pagina.wait_for_timeout(800)

    pagina.screenshot(
        path=str(DESTINO / nome),
        full_page=False,
        animations="disabled"
    )

    print(f"[OK] Imagem salva: {nome}")


def executar():

    with sync_playwright() as playwright:

        navegador = playwright.chromium.launch(
            headless=False
        )

        contexto = navegador.new_context(
            viewport={
                "width": 1600,
                "height": 1000
            },
            device_scale_factor=2,
            color_scheme="dark",
            locale="pt-BR"
        )

        pagina = contexto.new_page()

        try:

            print("Abrindo FinanceLab...")

            pagina.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=120000
            )

            capturar(
                pagina,
                "inicio.png",
                "Aguarde o carregamento da página inicial."
            )

            capturar(
                pagina,
                "indicadores.png",
                "Posicione a tela nos indicadores econômicos."
            )

            capturar(
                pagina,
                "investimentos.png",
                "Abra a aba Investimentos e configure uma simulação."
            )

            capturar(
                pagina,
                "graficos.png",
                "Posicione a tela no gráfico de evolução patrimonial."
            )

            capturar(
                pagina,
                "tributacao.png",
                "Expanda a tabela de tributação por aporte."
            )

            print("\nCapturas concluídas!")
            print(f"\nPasta: {DESTINO}")

            for arquivo in sorted(DESTINO.glob("*.png")):
                print(f" - {arquivo.name}")

            input("\nPressione Enter para finalizar...")

        finally:
            navegador.close()


if __name__ == "__main__":
    executar()