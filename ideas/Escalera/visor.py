import csv,json
from pathlib import Path
from paso import FPS
dir=Path(__file__).parent
data=[[row['contactos'].split(),float(row['minimo_max_fuerza_pinza_L1_en_pesos'])] for row in csv.DictReader((dir/'contactos.csv').open())]
text=(dir/'visor.html').read_text(encoding='utf8').replace('DATA_GT',json.dumps(data)).replace('FPS_GT',str(FPS))
(dir/'Visor-RobotGT.html').write_text(text,encoding='utf8')
