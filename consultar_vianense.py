import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

unidades = [
    ("Vianense - Sao Benedito", "São Benedito", "Nova Iguaçu", "Estrada Luís de Lemos, 585/591, CEP 26020-810"),
    ("Vianense - Austin", "Austin", "Nova Iguaçu", "Rua Coronel Monteiro de Barros, 56, 60 e 64, CEP 26393-010"),
    ("Vianense - Miguel Couto", "Miguel Couto", "Nova Iguaçu", "Estrada Deputado Darcílio Ayres Raunheitti, 120, CEP 26070-461"),
    ("Vianense - Santa Rita", "Santa Rita", "Nova Iguaçu", "Estrada de Adrianópolis, 2779, CEP 26050-000"),
    ("Vianense - Andrade Araujo", "Andrade Araújo", "Nova Iguaçu", "Rua Clara de Araújo, 1000, CEP 26010-390"),
    ("Vianense - Centro", "Centro", "Nova Iguaçu", "Rua Doutor Thibau, 80, loja 7, CEP 26255-160"),
    ("Vianense - Jardim Guandu", "Jardim Guandu", "Nova Iguaçu", "Estrada Rio São Paulo, 1800, CEP 26365-240"),
    ("Vianense - Jardim Alvorada", "Jardim Alvorada", "Nova Iguaçu", "Avenida Abílio Augusto Távora, 2956, CEP 26275-580"),
    ("Vianense - Piam", "Piam", "Belford Roxo", "Avenida Retiro da Imprensa, 1423/1455, CEP 26112-180"),
    ("Vianense - Nilopolis", "Centro", "Nilópolis", "Estrada Marechal Castelo Branco, 555, CEP 26525-122"),
    ("Vianense - Gramacho", "Gramacho", "Duque de Caxias", "Avenida Presidente Kennedy, 2396/2398, CEP 25020-000"),
    ("Vianense - Imbarie", "Imbariê", "Duque de Caxias", "Praça Constituição, 13 e 25, CEP 25266-000"),
    ("Vianense - Sao Joao", "Jardim Meriti", "São João de Meriti", "Avenida Presidente Lincoln, 307, CEP 25555-201"),
]

print("\nCONSULTA DE 13 UNIDADES VIANENSE")
print("Somente consulta. Nenhum cadastro será realizado.\n")

for nome, bairro, cidade, endereco in unidades:
    consulta = f"{endereco}, {bairro}, {cidade}, RJ, Brasil"
    params = urlencode({
        "q": consulta,
        "format": "jsonv2",
        "limit": 3,
        "countrycodes": "br"
    })
    req = Request(
        "https://nominatim.openstreetmap.org/search?" + params,
        headers={"User-Agent": "LogiJovem/1.0 (branch address validation)"}
    )

    print("\n" + "=" * 65)
    print(nome, "|", bairro, "|", cidade)

    try:
        with urlopen(req, timeout=25) as resposta:
            resultados = json.loads(resposta.read().decode("utf-8"))

        if not resultados:
            print("SEM RESULTADO")
        else:
            for numero, item in enumerate(resultados, 1):
                print(f"\nOPÇÃO {numero}: {item.get('display_name')}")
                print("Latitude:", item.get("lat"))
                print("Longitude:", item.get("lon"))

    except Exception as erro:
        print("ERRO:", erro)

    time.sleep(1.2)

print("\nCONSULTA TERMINADA. BANCO NÃO ALTERADO.")
