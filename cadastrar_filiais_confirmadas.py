import json
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from catalogo.models import Filial

filiais = [
    ("Assai - Nova Iguacu Centro", "Centro", "Nova Iguaçu", "Avenida Marechal Floriano Peixoto, 1448"),
    ("Vianense - Centro", "Centro", "Nova Iguaçu", "Travessa Doutor Tibau, 80"),
    ("Supermarket - Centro Thibau", "Centro", "Nova Iguaçu", "Rua Doutor Thibau, 60"),
    ("Supermarket - Calcadao", "Centro", "Nova Iguaçu", "Avenida Marechal Floriano Peixoto, 2422"),
    ("Atacadao - Maria da Luz", "Maria da Luz", "Nova Iguaçu", "Rua Alan Kardec, 464"),

    ("Assai - Rio Dutra", "Jacutinga", "Mesquita", "Rodovia Presidente Dutra, 10521"),
    ("Supermarket - Mesquita", "Centro", "Mesquita", "Rua Parana, 14"),

    ("Prezunic - Nilopolis", "Centro", "Nilópolis", "Avenida Getulio de Moura, 1591"),
    ("Rio Sul - Nilopolis", "Centro", "Nilópolis", "Avenida Getulio de Moura, 2605"),

    ("Atacadao - Belford Roxo", "Centro", "Belford Roxo", "Avenida Jorge Julio da Costa dos Santos, 200"),
    ("Rio Sul - Heliopolis", "Heliopolis", "Belford Roxo", "Avenida Julio de Amorim Pereira, 134"),

    ("Supermarket - Queimados", "Pacaembu", "Queimados", "Rua Vereador Marinho Hemeterio Oliveira, 900"),
    ("Rede Economia - Queimados", "Parque", "Queimados", "Avenida Doutor Pedro Jorge, 352"),
    ("Rio Sul - Queimados", "Centro", "Queimados", "Rua Vereador Marinho Hemeterio Oliveira, 150"),

    ("Rio Sul - Japeri", "Nova Belem", "Japeri", "Estrada Miguel Pereira, 633"),

    ("Assai - Sao Joao de Meriti", "Jardim Jose Bonifacio", "São João de Meriti", "Rodovia Presidente Dutra, 4301"),
    ("Dom Atacadista - Sao Joao", "Venda Velha", "São João de Meriti", "Rua Maria Soares Sendas, 4200"),
    ("Guanabara - Sao Joao", "Centro", "São João de Meriti", "Avenida Nossa Senhora das Gracas, 222"),

    ("Assai - Duque de Caxias", "Vila Centenario", "Duque de Caxias", "Avenida Governador Leonel de Moura Brizola, 2973"),
]

def localizar(endereco, cidade):
    consulta = f"{endereco}, {cidade}, RJ, Brasil"
    params = urlencode({
        "q": consulta,
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "br"
    })
    url = "https://nominatim.openstreetmap.org/search?" + params
    req = Request(url, headers={
        "User-Agent": "LogiJovem-BranchSetup/1.0 (branch database)"
    })
    with urlopen(req, timeout=30) as resposta:
        dados = json.loads(resposta.read().decode("utf-8"))

    if not dados:
        return None

    item = dados[0]
    exibicao = item.get("display_name", "")
    numero = re.search(r"\b\d+[A-Za-z]?\b", endereco)

    if numero and numero.group(0).lower() not in exibicao.lower():
        return None

    return round(float(item["lat"]), 6), round(float(item["lon"]), 6), exibicao

encontradas = []
pendentes = []

print("\nCONSULTANDO AS UNIDADES. Aguarde...\n")

for nome, bairro, cidade, endereco in filiais:
    try:
        resultado = localizar(endereco, cidade)
        if resultado:
            lat, lon, exibicao = resultado
            encontradas.append({
                "nome": nome,
                "bairro": bairro,
                "cidade": cidade,
                "endereco": f"{endereco}, {bairro}, {cidade} - RJ",
                "latitude": lat,
                "longitude": lon,
                "localizacao": exibicao
            })
            print(f"\nLOCALIZADA: {nome} | {cidade}")
            print("Resultado:", exibicao)
            print("Coordenadas:", lat, lon)
        else:
            pendentes.append((nome, cidade, endereco))
            print(f"\nPENDENTE: {nome} | {cidade}")
    except Exception as erro:
        pendentes.append((nome, cidade, endereco))
        print(f"\nERRO: {nome} | {erro}")

    time.sleep(1.1)

print("\n========== RESUMO ==========")
print("Localizadas:", len(encontradas))
print("Pendentes:", len(pendentes))

for nome, cidade, endereco in pendentes:
    print("PENDENTE:", nome, "|", cidade, "|", endereco)

if encontradas:
    confirmacao = input(
        "\nConfira os resultados. Digite CADASTRAR para gravar "
        "somente as unidades localizadas: "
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

        print("\nCADASTRO FINALIZADO")
        print("Novas filiais:", criadas)
        print("Já existentes:", existentes)
        print("Total no banco:", Filial.objects.count())
    else:
        print("\nCANCELADO. Nenhuma filial foi gravada.")
else:
    print("\nNenhuma unidade foi cadastrada.")
