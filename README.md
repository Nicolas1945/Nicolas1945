# Nicolas Pereira de Souza

Engenheiro florestal. Trabalho com sensoriamento remoto, drones e visão computacional aplicados a florestas e agricultura.

Já atuei em projetos de manejo do solo, prevenção de incêndios florestais e conservação de bacias hidrográficas. No mestrado em Engenharia Agrícola usei imagens de drone e redes neurais para detectar doenças no café. Hoje uso as mesmas ferramentas para mapear plantios, acompanhar mudanças de uso do solo e automatizar tarefas de geoprocessamento.

## Projetos abertos

[**Pulso Verde**](https://github.com/Nicolas1945/pulso-verde): quantos dias a vegetação de Mato Grosso do Sul leva para responder à chuva. Cruza dez anos de NDVI (MODIS) com chuva (CHIRPS) no Google Earth Engine, pixel a pixel. O atraso mediano no estado é de 48 dias.

<a href="https://github.com/Nicolas1945/pulso-verde"><img src="https://raw.githubusercontent.com/Nicolas1945/pulso-verde/main/figuras/pulso_verde_ms.gif" width="420" alt="Animação do verde chegando a Mato Grosso do Sul nos dias seguintes à chuva"></a>

[**AgriSeg U-Net**](https://github.com/Nicolas1945/AgriSeg_UNet): segmentação de imagens agrícolas com U-Net para achar falhas de plantio, resíduos de madeira e padrões de plantio. Recorta as imagens, treina, faz a predição e exporta o resultado em shapefile.

## Projetos de trabalho

O código e os dados destes ficam em repositórios privados. As animações são desenhos que mostram o que cada ferramenta faz, não resultados reais.

### Visão computacional em imagens de drone

<table>
<tr><td width="50%" valign="top"><img src="assets/tracado.gif" width="100%" alt="TRAÇADO"><br><b>TRAÇADO</b><br>Rede U-Net que traça estradas florestais em ortofotos e entrega a linha pronta para o GIS.</td><td width="50%" valign="top"><img src="assets/clareia.gif" width="100%" alt="CLAREIA"><br><b>CLAREIA</b><br>Encontra falhas de plantio a partir de 50 m² em imagens de drone.</td></tr>
<tr><td width="50%" valign="top"><img src="assets/joio.gif" width="100%" alt="JOIO"><br><b>JOIO</b><br>Mapeia mato em imagens RGB de drone, para orientar o controle.</td><td width="50%" valign="top"><img src="assets/censo_mudas.gif" width="100%" alt="CENSO_MUDAS"><br><b>CENSO_MUDAS</b><br>Conta mudas e compara dois voos para ver o que mudou entre eles.</td></tr>
<tr><td width="50%" valign="top"><img src="assets/pilhacerta.gif" width="100%" alt="PilhaCerta"><br><b>PilhaCerta</b><br>Conta toras e estima o volume de pilhas de madeira por uma foto do celular, sem internet.</td><td width="50%" valign="top"><img src="assets/argos.gif" width="100%" alt="ARGOS"><br><b>ARGOS</b><br>Conta e separa machos e fêmeas de vespas usadas no controle biológico, por foto, num app de celular.</td></tr>
<tr><td width="50%" valign="top"><img src="assets/crivo.gif" width="100%" alt="CRIVO"><br><b>CRIVO</b><br>Revisão rápida dos rótulos duvidosos (sim, não, dúvida) antes de treinar qualquer modelo.</td><td width="50%"></td></tr>
</table>

### LiDAR e satélite

<table>
<tr><td width="50%" valign="top"><img src="assets/sulco.gif" width="100%" alt="SULCO"><br><b>SULCO</b><br>Acha sulcos de erosão no modelo de terreno gerado por LiDAR.</td><td width="50%" valign="top"><img src="assets/ecosucessao.gif" width="100%" alt="EcoSucessão"><br><b>EcoSucessão</b><br>Cruza altura do dossel (LiDAR) com Sentinel-2 para acompanhar a regeneração em áreas de conservação.</td></tr>
<tr><td width="50%" valign="top"><img src="assets/harpia.gif" width="100%" alt="HARPIA"><br><b>HARPIA</b><br>Painel do analista: MapBiomas, imagens de satélite, desmatamento (PRODES) e fogo de cada imóvel ao longo dos anos.</td><td width="50%" valign="top"><img src="assets/tecelao.gif" width="100%" alt="TECELÃO"><br><b>TECELÃO</b><br>Monta mosaicos de imagens de satélite para áreas do tamanho de um estado.</td></tr>
</table>

### Incêndios florestais

<table>
<tr><td width="50%" valign="top"><img src="assets/ignis.gif" width="100%" alt="IGNIS"><br><b>IGNIS</b><br>Apoio à decisão no combate: focos, equipes e rotas num mapa web (FastAPI e MapLibre).</td><td width="50%" valign="top"><img src="assets/aceiro.gif" width="100%" alt="Aceiro"><br><b>Aceiro</b><br>App que manda o alerta de fogo do produtor para a brigada mesmo sem internet.</td></tr>
<tr><td width="50%" valign="top"><img src="assets/ignis_mapas.gif" width="100%" alt="IGNIS Mapas"><br><b>IGNIS Mapas</b><br>Mapeia a área queimada com imagens de satélite depois de cada incêndio.</td><td width="50%"></td></tr>
</table>

### Operação de campo

<table>
<tr><td width="50%" valign="top"><img src="assets/spaa.gif" width="100%" alt="SPAA"><br><b>SPAA</b><br>Planeja aplicações aéreas, de drone ou avião, em áreas florestais.</td><td width="50%" valign="top"><img src="assets/barraginha.gif" width="100%" alt="BARRAGINHA"><br><b>BARRAGINHA</b><br>Indica onde construir bacias que seguram a água da chuva que corre pelas estradas.</td></tr>
</table>

## Ferramentas

| Ferramenta                | Uso                                                              |
| ------------------------- | ---------------------------------------------------------------- |
| Python                    | Processamento de imagens, modelos de IA, automação               |
| PyTorch, YOLO, Detectron2 | Segmentação e detecção de objetos em imagens de drone e satélite |
| Google Earth Engine       | Séries temporais, NDVI, seleção automática de imagens            |
| LiDAR                     | Modelos de terreno e altura do dossel                            |
| R                         | Estatística e gráficos de dados ambientais                       |
| QGIS, ArcGIS Pro          | Geoprocessamento                                                 |
| DroneDeploy, Pix4D        | Ortomosaicos, NDVI, MDS/MDT                                      |

## Cursos

- Python (Santander Open Academy)
- Processamento de imagens de satélite no R (RadarGeo)
- Especialização em Google Earth Engine com Python (MasterGIS)
- Especialização em visão computacional (Sigmoidal)
- Visão computacional e IA aplicadas ao geoprocessamento (AmbGeo)
