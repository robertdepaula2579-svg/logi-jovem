from catalogo.models import Orientacao, Aviso, Filial

conteudos = {
    "GERAL": [
        ("Direitos e responsabilidades do jovem aprendiz", "Conheça as atividades previstas no seu contrato de aprendizagem. Em caso de dúvida sobre uma tarefa, procure seu supervisor ou responsável pelo programa."),
        ("Segurança no ambiente de trabalho", "Respeite as orientações de segurança, utilize os equipamentos de proteção indicados e comunique situações de risco ao responsável."),
        ("Comunicação profissional", "Mantenha uma comunicação respeitosa com colegas, supervisores e clientes. Em caso de dificuldade, peça orientação."),
    ],
    "REPOSICAO": [
        ("Organização das prateleiras", "Aprenda a organização das seções e dos produtos. Faça atividades de organização somente conforme orientação e supervisão."),
        ("Identificação de preços", "Observe etiquetas e informações dos produtos. Ao encontrar divergências, comunique ao funcionário responsável."),
        ("Validade dos produtos", "Conheça os procedimentos de identificação de validade e comunique produtos próximos do vencimento ao responsável."),
    ],
    "ESTOQUE": [
        ("Organização do estoque", "Conheça a divisão dos espaços e os critérios de organização. Respeite os limites de acesso e as orientações de segurança."),
        ("Identificação de mercadorias", "Aprenda a reconhecer produtos, embalagens e códigos utilizados no controle de estoque."),
        ("Conferência acompanhada", "Observe como é realizada a conferência de mercadorias, sempre acompanhado por um funcionário responsável."),
    ],
    "CAIXA": [
        ("Atendimento ao cliente", "Pratique cordialidade, atenção e comunicação respeitosa. Encaminhe dúvidas e situações que não souber resolver ao operador responsável."),
        ("Conhecendo o código de barras", "Aprenda como os códigos de barras identificam os produtos e como funciona a leitura no caixa."),
        ("Organização do checkout", "Conheça os procedimentos de organização e conservação do espaço de atendimento."),
    ],
    "FRENTE": [
        ("Conhecendo a frente de loja", "Identifique as áreas da frente de loja e conheça as funções dos profissionais que trabalham nesse setor."),
        ("Orientação ao cliente", "Aprenda a receber dúvidas e encaminhar os clientes ao setor adequado."),
        ("Organização dos carrinhos", "Conheça os procedimentos de organização dos carrinhos, respeitando as orientações de segurança."),
    ],
    "ADMINISTRATIVO": [
        ("Organização de documentos", "Conheça os critérios de organização e arquivamento de documentos, respeitando as regras de confidencialidade."),
        ("Introdução às planilhas", "Aprenda a identificar linhas, colunas, células e informações básicas em planilhas."),
        ("Comunicação interna", "Conheça os canais utilizados para encaminhar informações e solicitações entre os setores."),
    ],
}

novas_orientacoes = 0

for setor, lista in conteudos.items():
    for ordem, (titulo, conteudo) in enumerate(lista, start=1):
        _, criado = Orientacao.objects.get_or_create(
            setor=setor,
            titulo=titulo,
            defaults={
                "conteudo": conteudo,
                "ordem": ordem,
                "ativo": True,
            }
        )
        novas_orientacoes += int(criado)

filial = Filial.objects.get(id=1)

avisos = [
    (
        "Informativo de demonstração: segurança",
        "Lembrete educativo: respeite as orientações de segurança do setor e comunique situações de risco ao responsável.",
        "SEGURANCA",
    ),
    (
        "Informativo de demonstração: organização",
        "Lembrete educativo: mantenha os espaços de trabalho organizados conforme as orientações da equipe responsável.",
        "ESTOQUE",
    ),
    (
        "Informativo de demonstração: comunicação",
        "Em caso de dúvidas sobre tarefas, horários ou procedimentos, procure seu supervisor ou responsável.",
        "GERAL",
    ),
]

novos_avisos = 0

for titulo, mensagem, categoria in avisos:
    _, criado = Aviso.objects.get_or_create(
        filial=filial,
        titulo=titulo,
        defaults={
            "mensagem": mensagem,
            "categoria": categoria,
            "prioridade": "NORMAL",
            "ativo": True,
        }
    )
    novos_avisos += int(criado)

print("NOVAS ORIENTACOES:", novas_orientacoes)
print("TOTAL DE ORIENTACOES:", Orientacao.objects.count())
print("NOVOS AVISOS:", novos_avisos)
print("TOTAL DE AVISOS:", Aviso.objects.count())
print("FILIAL DOS AVISOS:", filial.nome)
