import os
from fpdf import FPDF


SECOES = [
    (
        "1. Politica de Ferias",
        (
            "Todo colaborador tem direito a 30 dias corridos de ferias anuais, conforme previsto "
            "na Consolidacao das Leis do Trabalho (CLT). O periodo de ferias deve ser comunicado "
            "ao gestor imediato com antecedencia minima de 30 dias corridos antes do inicio do "
            "descanso. A empresa podera parcelar as ferias em ate tres periodos, desde que um deles "
            "nao seja inferior a 14 dias corridos e os demais nao sejam inferiores a 5 dias. "
            "O colaborador tem direito a conversao de ate um terco das ferias em abono pecuniario, "
            "devendo solicitar com 15 dias de antecedencia. A remuneracao de ferias sera paga com "
            "acrescimo de um terco do salario normal. Ferias coletivas poderao ser concedidas em "
            "periodos definidos pela empresa, com comunicacao com antecedencia minima de 15 dias."
        ),
    ),
    (
        "2. Home Office",
        (
            "A TechBrasil adota o modelo hibrido de trabalho, permitindo ate dois dias por semana "
            "em regime de home office para colaboradores que exercem funcoes compativeis com o "
            "trabalho remoto. Para fazer jus ao beneficio, o colaborador deve manter o mesmo nivel "
            "de produtividade e disponibilidade durante todo o horario de trabalho. A empresa "
            "concede auxilio mensal de R$ 150,00 para custeio parcial de internet residencial. "
            "Alem disso, disponibiliza em regime de comodato um kit ergonomico composto por suporte "
            "para notebook, teclado e mouse externos. O colaborador e responsavel pela guarda e "
            "manutencao dos equipamentos fornecidos. Em caso de necessidade presencial, o gestor "
            "pode solicitar com antecedencia minima de 24 horas. Novos colaboradores em periodo "
            "de experiencia nao tem acesso ao home office nos primeiros noventa dias de contrato."
        ),
    ),
    (
        "3. Beneficios",
        (
            "A TechBrasil oferece um pacote completo de beneficios aos seus colaboradores. "
            "O Vale-Refeicao e fornecido no valor de R$ 45,00 por dia util efetivamente trabalhado, "
            "creditado em cartao de beneficios ate o ultimo dia util do mes anterior. O Vale-Transporte "
            "cobre integralmente o trajeto casa-empresa-casa, ou o colaborador pode optar por "
            "auxilio-combustivel calculado com base na quilometragem declarada e aprovada pelo RH. "
            "O plano de saude cobre o colaborador e seus dependentes legais, com coparticipacao de "
            "20% nas consultas e exames. O plano odontologico e fornecido sem custo para o titular. "
            "Todos os colaboradores tem acesso ao Gympass na categoria Silver. No mes do aniversario, "
            "o colaborador tem direito a um dia de folga remunerada. A empresa oferece ainda seguro "
            "de vida em grupo e participacao nos lucros e resultados, calculada anualmente."
        ),
    ),
    (
        "4. Jornada de Trabalho",
        (
            "A jornada de trabalho padrao na TechBrasil e de oito horas diarias e quarenta e quatro "
            "horas semanais. O horario funciona em janela flexivel entre 7h e 19h, desde que cumprido "
            "o intervalo minimo de uma hora para o almoco. Horas extras devem ser compensadas no "
            "banco de horas em ate seis meses ou pagas com adicional de 50% em dias uteis e 100% "
            "em feriados e fins de semana. As sextas-feiras, o expediente de todos os colaboradores "
            "encerra as 17 horas. Reunioes com duracao superior a uma hora fora do horario central "
            "de trabalho precisam de aprovacao previa do gestor. O trabalho nos finais de semana "
            "e permitido apenas em situacoes de urgencia devidamente justificadas e deve ser "
            "compensado em dobro por meio de folga equivalente no banco de horas do colaborador."
        ),
    ),
    (
        "5. Licencas e Afastamentos",
        (
            "A TechBrasil concede licenca-maternidade de 180 dias, sendo 120 dias garantidos por "
            "lei e mais 60 dias como beneficio adicional da empresa. A licenca-paternidade e de "
            "20 dias corridos, superior ao minimo legal de 5 dias. Em caso de falecimento de conjuge, "
            "companheiro, pais, filhos ou irmaos, o colaborador tem direito a 5 dias de licenca "
            "nojo remunerada. Para casamento, sao concedidos 5 dias de licenca remunerada. "
            "Colaboradores que necessitarem de afastamento por doenca devem apresentar atestado "
            "medico ao RH no prazo maximo de 48 horas. Os primeiros 15 dias de afastamento por "
            "doenca sao remunerados pela empresa. A partir do decimo sexto dia, o colaborador e "
            "encaminhado para o auxilio-doenca do INSS. Licencas para acompanhamento de dependentes "
            "sao analisadas individualmente pelo departamento de recursos humanos da empresa."
        ),
    ),
]


def criar_pasta_docs() -> None:
    os.makedirs("docs", exist_ok=True)


def adicionar_secao(pdf: FPDF, titulo: str, conteudo: str) -> None:
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, titulo, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, conteudo)
    pdf.ln(8)


def gerar_pdf_exemplo(caminho: str = "docs/exemplo.pdf") -> None:
    criar_pasta_docs()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(left=20, top=20, right=20)
    pdf.set_auto_page_break(auto=True, margin=20)

    # Titulo principal do documento
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 14, "Manual de Politicas de RH - TechBrasil S.A.", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    # Subtitulo com versao e data
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, "Versao 3.2 | Vigencia: Janeiro de 2025 | Departamento de Recursos Humanos", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(10)

    for titulo, conteudo in SECOES:
        adicionar_secao(pdf, titulo, conteudo)

    pdf.output(caminho)
    print(f"PDF gerado: {caminho}")


if __name__ == "__main__":
    gerar_pdf_exemplo()
