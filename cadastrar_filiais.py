import json
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from catalogo.models import Filial

filiais = [
    # NOVA IGUACU
    ("Assai - Centro", "Centro", "Nova Iguaçu", "Avenida Marechal Floriano Peixoto, 1448"),
    ("Guanabara - Centro", "Centro", "Nova Iguaçu", "Avenida Marechal Floriano Peixoto, 1552"),
    ("Assai - Via Light", "Santa Eugenia", "Nova Iguaçu", "Avenida Tancredo Neves, 3424"),
    ("Atacadao - Maria da Luz", "Maria da Luz", "Nova Iguaçu", "Rua Alan Kardec, 464"),
    ("Atacadao - Comendador Soares", "Comendador Soares", "Nova Iguaçu", "Rodovia Presidente Dutra, km 185"),
    ("Super Bom - Vila Nova", "Vila Nova", "Nova Iguaçu", "Avenida Carlos Marques Rollo, 995"),
    ("Royal - Rancho Novo", "Rancho Novo", "Nova Iguaçu", "Rua Deputado Darcilio Ayres Raunhetti, 150"),
    ("Vianense - Centro", "Centro", "Nova Iguaçu", "Travessa Doutor Tibau, 80, loja 7"),
    ("Supermarket - Centro", "Centro", "Nova Iguaçu", "Rua Doutor Thibau, 60"),
    ("Campeao - Centro", "Centro", "Nova Iguaçu", "Rua Governador Portela, 1231"),
    ("Dom Atacadista - Jardim Tropical", "Jardim Tropical", "Nova Iguaçu", "Rodovia Presidente Dutra, 13900"),

    # MESQUITA
    ("Assai - Rio Dutra", "Jacutinga", "Mesquita", "Rodovia Presidente Dutra, 10521"),
    ("Dom Atacadista - Mesquita", "Bairro Industrial", "Mesquita", "Rodovia Presidente Dutra, 10201B"),
    ("Supermarket - Centro", "Centro", "Mesquita", "Rua Parana, 14"),
    ("Casa do Sabao - Centro", "Centro", "Mesquita", "Rua Mister Watkins, 65"),
    ("Maringa - Edson Passos", "Edson Passos", "Mesquita", "Avenida Marechal Castelo Branco, 117"),

    # NILOPOLIS
    ("Prezunic - Centro", "Centro", "Nilópolis", "Avenida Getulio de Moura, 1591"),
    ("Casa do Sabao - Centro", "Centro", "Nilópolis", "Avenida Getulio de Moura, 1651"),
    ("Supermarket - Centro", "Centro", "Nilópolis", "Estrada Marechal Castelo Branco, 1569"),

    # BELFORD ROXO
    ("Atacadao - Centro", "Centro", "Belford Roxo", "Avenida Jorge Julio da Costa dos Santos, 200"),
    ("SK Atacarejo - Areia Branca", "Areia Branca", "Belford Roxo", "Estrada Mineira, 931"),
    ("Rio Sul - Heliópolis", "Heliópolis", "Belford Roxo", "Avenida Julio de Amorim Pereira, 134"),

    # QUEIMADOS
    ("Supermarket - Pacaembu", "Pacaembu", "Queimados", "Rua Vereador Marinho Hemeterio Oliveira, 900"),
    ("Rede Economia - Parque", "Parque", "Queimados", "Avenida Doutor Pedro Jorge, 352"),
    ("Rio Sul - Centro", "Centro", "Queimados", "Rua Vereador Marinho Hemeterio Oliveira, 150"),
    ("Casa do Sabao - Parque", "Parque", "Queimados", "Avenida Doutor Pedro Jorge, 119"),

    # JAPERI
    ("Rio Sul - Japeri", "Nova Belem", "Japeri", "Estrada Miguel Pereira, 633"),
    ("Supermarket - Engenheiro Pedreira", "Engenheiro Pedreira", "Japeri", "Rua Oliver Ramos de Oliveira, 300"),

    # SAO JOAO DE MERITI
    ("Assai - Dutra", "Jardim Jose Bonifacio", "São João de Meriti", "Rodovia Presidente Dutra, 4301"),
    ("Dom Atacadista - Venda Velha", "Venda Velha", "São João de Meriti", "Rua Maria Soares Sendas, 4200"),
    ("Guanabara - Centro", "Centro", "São João de Meriti", "Avenida Nossa Senhora das Gracas, 222"),

    # DUQUE DE CAXIAS
    ("Assai - Vila Centenario", "Vila Centenario", "Duque de Caxias", "Avenida Governador Leonel de Moura Brizola, 2973"),
    ("Dom Atacadista - Vila Sao Luis", "Vila Sao Luis", "Duque de Caxias", "Rodovia Washington Luiz, 3853"),
]

def localizar(endereco, cidade):
    consulta = f"{endereco}, {cidade}, Rio de Janeiro, Brasil"
    parametros = urlencode({
        "q": consulta,
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "br"
    })
    url = "https://nominatim.openstreetmap.org/search?" + parametros
    pedido = Request(
        url,
        headers={"User-Agent": "LogiJovem-BranchSetup/1.0"}
    )
    with urlopen(pedido, timeout=25) as resposta:
        dados = json.loads(resposta.read().decode("utf-8"))

    if not dados:
        return None

    resultado = dados[0]
    exibicao = resultado.get("display_name", "")
    numero = re.search(r"\b\d+[A-Za-z]?\b", endereco)

    # Evita aceitar resultado que não identifica o número do endereço.
    if numero and numero.group(0).lower() not in exibicao.lower():
        return None

    return (
        float(resultado["lat"]),
        float(resultado["lon"]),
        exibicao
    )

encontradas = []
pendentes = []

print("\nCONSULTANDO ENDERECOS. Aguarde...\n")

for nome, bairro, cidade, endereco in filiais:
    try:
        resultado = localizar(endereco, cidade)
        if resultado:
            lat, lon, exibicao = resultado
            encontradas.append({
                "nome": nome,
                "bairro": bairro,
                "cidade": cidade,
                "endereco": f"{endereco} - {bairro}, {cidade} - RJ",
                "latitude": lat,
                "longitude": lon,
                "localizacao_encontrada": exibicao
            })
            print(f"LOCALIZADA: {nome} | {cidade}")
        else:
            pendentes.append((nome, cidade, endereco))
            print(f"NAO CONFIRMADA: {nome} | {cidade}")
    except Exception as erro:
        pendentes.append((nome, cidade, endereco))
        print(f"ERRO: {nome} | {erro}")

    time.sleep(1.1)

print("\n========== RESUMO ==========")
print("Encontradas:", len(encontradas))
print("Pendentes:", len(pendentes))

for item in encontradas:
    print(
        f"\n{item['nome']} | {item['cidade']}"
        f"\nEndereco localizado: {item['localizacao_encontrada']}"
        f"\nCoordenadas: {item['latitude']}, {item['longitude']}"
    )

if pendentes:
    print("\nENDERECOS QUE PRECISAM DE CONFERENCIA:")
    for nome, cidade, endereco in pendentes:
        print(f"- {nome} | {cidade} | {endereco}")

if not encontradas:
    print("\nNenhuma filial foi cadastrada.")
else:
    confirmacao = input(
        "\nConfira os enderecos acima. "
        "Digite CADASTRAR para gravar as filiais: "
    )

    if confirmacao == "CADASTRAR":
        criadas = 0
        existentes = 0

        for item in encontradas:
            _, criada = Filial.objects.get_or_create(
                nome=item["nome"],
                cidade=item["cidade"],
                defaults={
                    "bairro": item["bairro"],
                    "endereco": item["endereco"],
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                }
            )
            if criada:
                criadas += 1
            else:
                existentes += 1

        print("\nCADASTRO CONCLUIDO!")
        print("Novas filiais:", criadas)
        print("Ja existentes:", existentes)
        print("Total no banco:", Filial.objects.count())
    else:
        print("\nCANCELADO. Nenhuma filial foi gravada.")
