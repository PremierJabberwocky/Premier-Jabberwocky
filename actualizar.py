"""Descarga resultados y calendario, y escribe sitio/datos.json. Solo usa Python estandar."""
import csv, io, json, os, re, sys, time, urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

FD = os.environ.get("FD_BASE", "https://www.football-data.co.uk/mmz4281")
OF = os.environ.get("OF_BASE", "https://raw.githubusercontent.com/openfootball/football.json/master")
SALIDA = Path(__file__).resolve().parent / "sitio" / "datos.json"
NOMBRES = {"Manchester City": "Man City", "Manchester United": "Man United", "Newcastle United": "Newcastle",
           "Nottingham Forest": "Nott'm Forest", "Tottenham Hotspur": "Tottenham", "Brighton & Hove Albion": "Brighton",
           "West Ham United": "West Ham", "Wolverhampton Wanderers": "Wolves", "Leeds United": "Leeds",
           "Leicester City": "Leicester", "Ipswich Town": "Ipswich", "Coventry City": "Coventry", "Hull City": "Hull",
           "Norwich City": "Norwich", "Stoke City": "Stoke", "Swansea City": "Swansea", "Cardiff City": "Cardiff",
           "West Bromwich Albion": "West Brom", "Birmingham City": "Birmingham", "Derby County": "Derby",
           "Blackburn Rovers": "Blackburn", "Preston North End": "Preston", "Queens Park Rangers": "QPR"}


def bajar(url):
    for intento in range(3):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            b = urllib.request.urlopen(r, timeout=40).read()
            try:
                return b.decode("utf-8-sig")
            except UnicodeDecodeError:
                return b.decode("latin-1")
        except Exception as e:
            error = e
            time.sleep(3 * intento + 1)
    raise RuntimeError(f"No se pudo descargar {url}: {error}")


def nombre(x):
    x = re.sub(r"\s+(A?FC)$|^AFC\s+", "", x.strip())
    return NOMBRES.get(x, x)


def num(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() else f
    except (TypeError, ValueError):
        return None


def partidos(anio, liga):
    filas = []
    for r in csv.DictReader(io.StringIO(bajar(f"{FD}/{anio % 100:02d}{(anio + 1) % 100:02d}/{liga}.csv"))):
        gh, ga = num(r.get("FTHG")), num(r.get("FTAG"))
        f = (r.get("Date") or "").strip()
        if gh is None or ga is None or not f:
            continue
        d = datetime.strptime(f, "%d/%m/%Y" if len(f) == 10 else "%d/%m/%y").date().isoformat()
        filas.append([d, int(liga == "E1"), r["HomeTeam"].strip(), r["AwayTeam"].strip(), gh, ga] +
                     [num(r.get(c)) for c in ("HST", "AST", "HS", "AS", "HC", "AC", "HY", "AY", "HR", "AR")])
    return filas


def main():
    hoy = date.today()
    ini = hoy.year if hoy.month >= 8 else hoy.year - 1
    cal = json.loads(bajar(f"{OF}/{ini}-{(ini + 1) % 100:02d}/en.1.json"))["matches"]
    fx = [[int(re.search(r"\d+", m["round"])[0]), m["date"], nombre(m["team1"]), nombre(m["team2"])] for m in cal]
    equipos = sorted({f[2] for f in fx} | {f[3] for f in fx})
    if len(equipos) != 20 or len(fx) != 380:
        sys.exit(f"Calendario incompleto: {len(equipos)} equipos y {len(fx)} partidos")
    todo = []
    for a in range(ini - 5, ini + 1):
        for liga in ("E0", "E1"):
            p = partidos(a, liga)
            print(f"{liga} {a}/{(a + 1) % 100:02d}: {len(p)} partidos")
            todo += p
            time.sleep(0.5)
    inicio = f"{ini}-08-01"
    actual = [r for r in todo if r[1] == 0 and r[0] >= inicio]
    raros = {t for r in actual for t in r[2:4]} - set(equipos)
    if raros or not actual:
        sys.exit(f"Nombres sin reconocer o temporada vacia: {sorted(raros)}")
    malos = {t for r in todo for t in r[2:4] if not re.fullmatch(r"[\w .&'\-]+", t)}
    if malos:
        sys.exit(f"Nombres con caracteres inesperados: {malos}")
    ix = {t: i for i, t in enumerate(equipos)}
    h2 = [[r[0], ix[r[2]], ix[r[3]], r[4], r[5]] for r in todo if r[0] < inicio and r[2] in ix and r[3] in ix]
    corte = (date(ini, 8, 1) - timedelta(days=1101)).isoformat()
    filas = sorted((r for r in todo if r[0] >= corte), key=lambda r: r[0])
    nombres = sorted({t for r in filas for t in r[2:4]} | set(equipos))
    ni = {t: i for i, t in enumerate(nombres)}
    filas = [r[:2] + [ni[r[2]], ni[r[3]]] + (r[4:] if not r[1] and r[0] >= inicio else r[4:8]) for r in filas]
    prueba = json.loads((Path(__file__).resolve().parent / "prueba_historica.json").read_text(encoding="utf-8"))
    datos = dict(temporada=ini, teams=equipos, fx=[[f[0], f[1], ix[f[2]], ix[f[3]]] for f in fx],
                 h2=sorted(h2), names=nombres, rows=filas, **prueba)
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Listo: {len(actual)} partidos de esta temporada, ultimo {max(r[0] for r in actual)}")


if __name__ == "__main__":
    main()
