from django.shortcuts import render
from catalogo.models import Filial
from math import radians, sin, cos, sqrt, atan2


def calcular_distancia(lat1, lon1, lat2, lon2):
    raio_terra = 6371

    lat1 = radians(float(lat1))
    lon1 = radians(float(lon1))
    lat2 = radians(float(lat2))
    lon2 = radians(float(lon2))

    diferenca_lat = lat2 - lat1
    diferenca_lon = lon2 - lon1

    a = (
        sin(diferenca_lat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(diferenca_lon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return raio_terra * c


def buscar_filiais(request):
    bairro = request.GET.get('bairro', '').strip()
    cidade = request.GET.get('cidade', '').strip()

    latitude = request.GET.get('latitude')
    longitude = request.GET.get('longitude')

    try:
        latitude = float(latitude) if latitude else None
        longitude = float(longitude) if longitude else None

        coordenadas_validas = (
            latitude is not None
            and longitude is not None
            and -90 <= latitude <= 90
            and -180 <= longitude <= 180
        )

    except (ValueError, TypeError):
        coordenadas_validas = False

    filiais = Filial.objects.all()

    if bairro:
        filiais = filiais.filter(bairro__icontains=bairro)

    if cidade:
        filiais = filiais.filter(cidade__icontains=cidade)

    resultados = []

    for filial in filiais:
        distancia = None

        if (
            coordenadas_validas
            and filial.latitude is not None
            and filial.longitude is not None
        ):
            distancia = calcular_distancia(
                latitude,
                longitude,
                filial.latitude,
                filial.longitude
            )

        resultados.append({
            'filial': filial,
            'distancia': distancia,
        })

    if coordenadas_validas:
        resultados.sort(
            key=lambda item: (
                item['distancia'] is None,
                item['distancia'] if item['distancia'] is not None else float('inf')
            )
        )

    contexto = {
        'resultados': resultados,
        'bairro_pesquisado': bairro,
        'cidade_pesquisada': cidade,
    }

    return render(request, 'localizacao/resultado.html', contexto)
