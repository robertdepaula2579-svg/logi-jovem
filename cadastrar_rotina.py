from catalogo.models import ModeloAtividade

atividades = {
    "REPOSICAO": [
        ("Conhecer a organização das gôndolas", "Identificar as seções e conhecer a organização dos produtos com orientação do responsável.", 3),
        ("Aprender a identificar etiquetas", "Observar etiquetas, preços e informações dos produtos, comunicando divergências ao responsável.", 3),
        ("Organizar produtos nas prateleiras", "Auxiliar na organização de produtos leves, respeitando a disposição e as orientações da equipe.", 5),
        ("Conhecer o sistema PEPS", "Aprender o conceito de primeiro que entra, primeiro que sai e observar sua aplicação com supervisão.", 5),
        ("Identificar produtos em falta", "Observar espaços vazios nas prateleiras e comunicar a necessidade de reposição ao responsável.", 5),
    ],
    "ESTOQUE": [
        ("Conhecer a organização do estoque", "Identificar áreas e critérios de organização do estoque acompanhado pelo responsável.", 3),
        ("Aprender a identificar produtos", "Reconhecer produtos, embalagens e códigos utilizados no controle de estoque.", 3),
        ("Auxiliar na organização de itens leves", "Organizar itens leves em locais apropriados, seguindo as orientações de segurança.", 5),
        ("Conhecer o controle de validade", "Aprender como são identificadas e registradas as datas de validade dos produtos.", 5),
        ("Aprender a conferência de mercadorias", "Acompanhar a conferência de mercadorias com um funcionário responsável.", 7),
    ],
    "CAIXA": [
        ("Conhecer o funcionamento do caixa", "Observar as etapas do atendimento e conhecer as funções do operador de caixa.", 3),
        ("Aprender sobre códigos de produtos", "Conhecer códigos de barras e entender como ocorre a identificação dos produtos.", 3),
        ("Conhecer os procedimentos de atendimento", "Aprender princípios de comunicação e cordialidade no atendimento ao cliente.", 5),
        ("Conhecer a organização do checkout", "Observar como são organizados os materiais e o espaço de atendimento.", 5),
        ("Conhecer os procedimentos de segurança", "Aprender as orientações internas de segurança e privacidade no atendimento.", 7),
    ],
    "FRENTE": [
        ("Conhecer a frente de loja", "Identificar as áreas da frente de loja e conhecer as atividades realizadas pela equipe.", 3),
        ("Aprender sobre atendimento ao cliente", "Conhecer formas de comunicação respeitosa e encaminhamento de dúvidas.", 3),
        ("Conhecer a organização dos carrinhos", "Aprender os procedimentos de organização dos carrinhos conforme as orientações de segurança.", 5),
        ("Conhecer os procedimentos de abertura", "Acompanhar a rotina de abertura da frente de loja com um responsável.", 5),
        ("Conhecer os procedimentos de fechamento", "Acompanhar a rotina de fechamento da frente de loja com um responsável.", 7),
    ],
    "ADMINISTRATIVO": [
        ("Conhecer os setores administrativos", "Identificar as áreas administrativas e compreender suas funções básicas.", 3),
        ("Aprender a organizar documentos", "Conhecer critérios de organização e arquivamento de documentos não confidenciais.", 3),
        ("Conhecer planilhas de controle", "Aprender a estrutura básica de planilhas utilizadas nas atividades administrativas.", 5),
        ("Aprender a registrar informações", "Praticar registros simples sob orientação, respeitando a confidencialidade dos dados.", 5),
        ("Conhecer a comunicação interna", "Aprender como são encaminhadas informações e solicitações entre os setores.", 7),
    ],
    "OUTRO": [
        ("Conhecer o ambiente de trabalho", "Identificar os espaços, setores e regras básicas da filial.", 3),
        ("Aprender normas de segurança", "Conhecer orientações de segurança e prevenção de acidentes.", 3),
        ("Desenvolver comunicação profissional", "Praticar comunicação respeitosa com colegas, responsáveis e clientes.", 5),
        ("Conhecer a rotina da equipe", "Observar as atividades da equipe e compreender a divisão de responsabilidades.", 5),
        ("Registrar o aprendizado", "Organizar um pequeno registro das atividades aprendidas durante a rotina.", 7),
    ],
}

novos = 0
existentes = 0

for setor, lista in atividades.items():
    for ordem, (titulo, descricao, prazo) in enumerate(lista, start=1):
        _, criado = ModeloAtividade.objects.get_or_create(
            setor=setor,
            titulo=titulo,
            defaults={
                "descricao": descricao,
                "prazo_dias": prazo,
                "ordem": ordem,
                "ativo": True,
            }
        )
        if criado:
            novos += 1
        else:
            existentes += 1

print("NOVOS MODELOS:", novos)
print("JÁ EXISTENTES:", existentes)
print("TOTAL NO CATÁLOGO:", ModeloAtividade.objects.count())
