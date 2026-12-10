from mevis import *
import numpy as np
import csv, os
from pathlib import Path
from datetime import datetime


def updateTGC(field=None):
    w = int(ctx.field('ImageLoad.sizeX').value)
    h = int(ctx.field('ImageLoad.sizeY').value)
    if w <= 0 or h <= 0:
        return
    k = float(ctx.field('gainTGC').value)
    gain = 1 + k * np.linspace(0, 1, h, dtype=np.float32)
    ramp = np.tile(gain[:, None], (1, w))[None, :, :]
    ctx.module('PythonImage').call('getInterface').setImage(
        ramp, minMaxValues=(1.0, 1.0 + k))


def resetParameters():
    for name, value in zip(('gamma', 'logarithme', 'alpha', 'beta', 'gainTGC'),
                           (0.5, 45.9859, 0.5, 0.7, 1.0)):
        ctx.field(name).value = value
    updateTGC()


def afficherProfils():
    updateTGC()
    ctx.field('RunPythonScript1.execute').touch()


def exporterStatistiques():
    names = ['Originale', 'Logarithme', 'Gamma', 'Egalisation globale',
             'Egalisation adaptative', 'TGC']
    fields = ['totalMinVal', 'totalMaxVal', 'totalMean',
              'totalVariance', 'totalStdDev']
    rows = []
    for i, name in enumerate(names):
        m = 'ImageStatistics' + (str(i) if i else '') + '.'
        if not ctx.field(m + 'resultsValid').value:
            print('Resultats invalides :', name)
            return
        rows.append([name] + [format(float(ctx.field(m + f).value), '.4f').replace('.', ',') for f in fields])
    p = Path.home() / 'Downloads' / ('EchoLab_resultats_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.csv')
    with p.open('w', newline='', encoding='utf-8-sig') as file:
        out = csv.writer(file, delimiter=';')
        out.writerow(['Traitement', 'Minimum', 'Maximum', 'Moyenne', 'Variance', 'Ecart-type'])
        out.writerows(rows)
    print('Exportation reussie :', p)
    os.startfile(str(p))
