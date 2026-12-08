from decimal import Decimal
from catalogo.models import Filial, Produto

produtos = [
    ("Arroz tipo 1 - 5 kg", "27.90", "Mercearia"),
    ("Feijão carioca - 1 kg", "7.99", "Mercearia"),
    ("Açúcar refinado - 1 kg", "4.49", "Mercearia"),
    ("Óleo de soja - 900 ml", "6.49", "Mercearia"),
    ("Macarrão espaguete - 500 g", "4.29", "Mercearia"),
    ("Molho de tomate - 300 g", "2.49", "Mercearia"),
    ("Farinha de trigo - 1 kg", "5.49", "Mercearia"),
    ("Café torrado e moído - 500 g", "19.90", "Mercearia"),
    ("Leite integral - 1 L", "5.49", "Laticínios"),
    ("Margarina - 500 g", "7.99", "Laticínios"),
    ("Biscoito cream cracker - 350 g", "5.49", "Biscoitos"),
    ("Refrigerante cola - 2 L", "9.99", "Bebidas"),
    ("Água mineral - 1,5 L", "2.99", "Bebidas"),
    ("Detergente líquido - 500 ml", "2.29", "Limpeza"),
    ("Água sanitária - 1 L", "3.49", "Limpeza"),
    ("Sabão em pó - 1,6 kg", "18.90", "Limpeza"),
    ("Papel higiênico - 12 rolos", "16.90", "Higiene"),
    ("Creme dental - 90 g", "4.99", "Higiene"),
    ("Banana prata - kg", "6.99", "Hortifruti"),
    ("Frango congelado - kg", "12.90", "Congelados"),
]

filiais = Filial.objects.all().order_by("id")
novos = 0
existentes = 0

for filial in filiais:
    for indice, (nome, preco_base, categoria) in enumerate(produtos, start=1):
        codigo = f"LJ{filial.id:03d}{indice:03d}"
        preco = Decimal(preco_base) + Decimal(filial.id % 7) * Decimal("0.05")
        quantidade = 15 + ((filial.id * 7 + indice * 11) % 80)

        produto, criado = Produto.objects.get_or_create(
            filial=filial,
            codigo_barras=codigo,
            defaults={
                "nome": nome,
                "descricao": f"{categoria} - Produto de demonstração",
                "quantidade_estoque": quantidade,
                "preco": preco,
            }
        )

        if criado:
            novos += 1
        else:
            existentes += 1

print("FILIAIS:", filiais.count())
print("NOVOS PRODUTOS:", novos)
print("PRODUTOS JÁ EXISTENTES:", existentes)
print("TOTAL DE PRODUTOS:", Produto.objects.count())
