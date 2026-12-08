import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

unidades = [
    ("Vianense - Sao Benedito", "São Benedito", "Nova Iguaçu", "Estrada Luís de Lemos, 585"),
    ("Vianense - Austin", "Austin", "Nova Iguaçu", "Rua Coronel Monteiro de Barros, 56"),
    ("Vianense - Miguel Couto", "Miguel Couto", "Nova Iguaçu", "Estrada Deputado Darcílio Ayres Raunheitti, 120"),
    ("Vianense - Santa Rita", "Santa Rita", "Nova Iguaçu", "Estrada de Adrianópolis, 2779"),
    ("Vianense - Andrade Araujo", "Andrade Araújo", "Nova Iguaçu", "Rua Clara de Araújo, 1000"),
    ("Vianense - Centro", "Centro", "Nova Iguaçu", "Rua Doutor Thibau, 80"),
    ("Vianense - Jardim Guandu", "Jardim Guandu", "Nova Iguaçu", "Estrada Rio São Paulo, 1800"),
    ("Vianense - Jardim Alvorada", "Jardim Nova Era", "Nova Iguaçu", "Avenida Abílio Augusto Távora, 2956"),
    ("Vianense - Piam", "Piam", "Belford Roxo", "Avenida Retiro da Imprensa, 1423"),
    ("Vianense - Nilopolis", "Centro", "Nilópolis", "Estrada Marechal Castelo Branco, 555"),
    ("Vianense - Gramacho", "Gramacho", "Duque de Caxias", "Avenida Presidente Kennedy, 2396"),
    ("Vianense - Imbarie", "Imbariê", "Duque de Caxias", "Praça Constituição, 13"),
    ("Vianense - Sao Joao", "Jardim Meriti", "São João de Meriti", "Avenida Presidente Lincoln, 307"),
    ("Assai - Nova Iguacu Centro", "Centro", "Nova Iguaçu", "Avenida Marechal Floriano Peixoto, 1448"),
    ("Assai - Via Light", "Nova Era", "Nova Iguaçu", "Avenida Tancredo Neves, 3424"),
    ("Atacadao - Maria da Luz", "Maria da Luz", "Nova Iguaçu", "Rua Alan Kardec, 464"),
    ("Atacadao - Comendador Soares", "Comendador Soares", "Nova Iguaçu", "Rodovia Presidente Dutra, km 185"),
    ("Rio Sul - Heliopolis", "Heliópolis", "Belford Roxo", "Avenida Júlio de Amorim Pereira, 134"),
    ("Rio Sul - Japeri", "Nova Belém", "Japeri", "Estrada Miguel Pereira, 633"),
    ("Rio Sul - Nilopolis", "Centro", "Nilópolis", "Avenida Getúlio de Moura, 2605"),
]

print("\nCONSULTA DE COORDENADAS - SEM CADASTRAR NO BANCO\n")

for nome, bairro, cidade, endereco in unidades:
    consulta = f"{endereco}, {bairro}, {cidade}, Rio de Janeiro, Brasil"
    params = urlencode({
        "q": consulta,
        "format": "jsonv2",
        "limit": 3,
        "countrycodes": "br"
    })
    url = "https://nominatim.openstreetmap.org/search?" + params
    req = Request(url, headers={
        "User-Agent": "LogiJovem-BranchSetup/1.0"
    })

    print("\n" + "=" * 65)
    print(nome, "|", cidade)
    print("Endereço informado:", endereco)

    try:
        with urlopen(req, timeout=30) as resposta:
            resultados = json.loads(resposta.read().decode("utf-8"))

        if not resultados:
            print("SEM RESULTADO")
        else:
            for i, item in enumerate(resultados, 1):
                print(f"\nOPÇÃO {i}: {item.get('display_name')}")
                print("Latitude:", item.get("lat"))
                print("Longitude:", item.get("lon"))

    except Exception as erro:
        print("ERRO NA CONSULTA:", erro)

    time.sleep(1.2)

print("\nCONSULTA FINALIZADA. NENHUMA FILIAL FOI CADASTRADA.")
