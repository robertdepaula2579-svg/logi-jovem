from catalogo.models import Filial

filiais = [
    ("Vianense - São Benedito", "São Benedito", "Nova Iguaçu", "Estrada Luís de Lemos, 585/591"),
    ("Vianense - Piam", "Piam", "Belford Roxo", "Avenida Retiro da Imprensa, 1423/1455"),
    ("Vianense - Austin", "Austin", "Nova Iguaçu", "Rua Cel. Monteiro de Barros, 56, 60 e 64"),
    ("Vianense - Miguel Couto", "Miguel Couto", "Nova Iguaçu", "Estrada Deputado Darcílio Ayres Raunhetti, 120"),
    ("Vianense - Santa Rita", "Santa Rita", "Nova Iguaçu", "Estrada de Adrianópolis, 2779"),
    ("Vianense - Andrade Araújo", "Andrade Araújo", "Nova Iguaçu", "Rua Clara de Araújo, 1000"),
    ("Vianense - Gramacho", "Gramacho", "Duque de Caxias", "Avenida Presidente Kennedy, 2396/2398"),
    ("Vianense - Imbariê", "Imbariê", "Duque de Caxias", "Praça Constituição, 13 e 25"),
    ("Vianense - Centro", "Centro", "Nova Iguaçu", "Rua Doutor Thibau, 80, loja 7"),
    ("Vianense - Jardim Guandu", "Jardim Guandu", "Nova Iguaçu", "Estrada Rio-São Paulo, 1800"),
    ("Vianense - Nilópolis", "Centro", "Nilópolis", "Estrada Marechal Castelo Branco, 555"),
    ("Vianense - Jardim Alvorada", "Jardim Nova Era", "Nova Iguaçu", "Avenida Abílio Augusto Távora, 2956"),
    ("Vianense - São João", "Jardim Meriti", "São João de Meriti", "Avenida Presidente Lincoln, 307"),
]

criadas = 0
existentes = 0

for nome, bairro, cidade, endereco in filiais:
    filial, criada = Filial.objects.get_or_create(
        nome=nome,
        defaults={
            "bairro": bairro,
            "cidade": cidade,
            "endereco": endereco,
            "latitude": None,
            "longitude": None,
        }
    )

    if criada:
        criadas += 1
        print("CRIADA:", filial)
    else:
        existentes += 1
        print("JÁ EXISTIA:", filial)

print("\nCADASTRO CONCLUÍDO")
print("Novas filiais:", criadas)
print("Já existentes:", existentes)
print("Total de filiais no banco:", Filial.objects.count())
