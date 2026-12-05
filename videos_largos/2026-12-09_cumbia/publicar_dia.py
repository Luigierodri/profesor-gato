# -*- coding: utf-8 -*-
"""Cumbia: sube y publica CADA pieza EL MISMO DÍA (pedido de Luigi 2 dic: nada privado esperando días).
Lo corre la tarea de Windows "ProfesorGato_Cumbia" ~40 min antes de cada hora y ~5 min después.
En cada corrida:
  - largo: si faltan <=45 min y no está subido → sube (privado con publishAt = hora), miniatura, .srt, playlist.
           si ya pasó la hora y sigue privado → lo pasa a público.
           ya público → comentario + episodio GATO-CAST (Spotify) con push.
  - shorts: lo mismo, cada uno en su día/hora (solo si el largo ya tiene URL).
Uso: python publicar_dia.py [dry]
"""
import json, os, subprocess, sys, traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).parent
REPO = BASE.parent.parent
sys.path.insert(0, str(REPO)); os.chdir(REPO)
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
try:
    import truststore; truststore.inject_into_ssl()
except Exception:
    pass
from publisher import subir_a_youtube, obtener_credenciales
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

DRY = "dry" in sys.argv[1:]
VENTANA = timedelta(minutes=45)
GATOCAST = Path(r"C:\Users\luigi\Desktop\gatocast")
META = json.loads((BASE / "metadata.json").read_text(encoding="utf-8"))
L = META["largo"]
ahora = datetime.now(timezone.utc)
log = lambda *a: print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def save():
    if not DRY:
        (BASE / "metadata.json").write_text(json.dumps(META, ensure_ascii=False, indent=1), encoding="utf-8")


def hora(x):
    return datetime.fromisoformat(x.replace("Z", "+00:00"))


def subir(item, ruta, md):
    """Sube privado programado a la hora pedida (o +15 min si ya pasó, y luego se publica)."""
    pa = hora(item["publish_at_utc"])
    if pa < ahora + timedelta(minutes=10):
        pa = ahora + timedelta(minutes=15)
    r = subir_a_youtube(ruta, md, dry_run=DRY, publish_at=pa.strftime("%Y-%m-%dT%H:%M:%SZ"))
    item["youtube_id"], item["url"] = r["video_id"], r["url"]
    item["subido"] = datetime.now().isoformat(timespec="seconds"); save()
    return r


def estado(yt, vid):
    it = yt.videos().list(part="status", id=vid).execute()["items"]
    return it[0]["status"] if it else None


def asegurar_publico(yt, item):
    st = estado(yt, item["youtube_id"])
    if st and st["privacyStatus"] != "public" and ahora >= hora(item["publish_at_utc"]) - timedelta(minutes=2):
        yt.videos().update(part="status", body={"id": item["youtube_id"], "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                                                                                     "embeddable": True, "publicStatsViewable": True}}).execute()
        log("  → pasado a PÚBLICO", item["youtube_id"]); return True
    return bool(st and st["privacyStatus"] == "public")


def comentar(yt, item, texto, clave):
    if item.get(clave):
        return
    try:
        c = yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": item["youtube_id"], "topLevelComment": {"snippet": {"textOriginal": texto}}}}).execute()
        item[clave] = c["id"]; save(); log("  comentario OK", c["id"])
    except Exception as e:
        log("  comentario falló:", str(e)[:150])


def spotify():
    if L.get("spotify") or DRY:
        return
    py = sys.executable
    subprocess.run([py, str(GATOCAST / "agregar_episodio.py"), str(BASE), "cumbia", L["publish_at_utc"]], check=True, cwd=GATOCAST)
    git = ["git", "-C", str(GATOCAST)]
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-qm", "feat(ep): la cumbia, la carrera de relevos"], check=False)
    subprocess.run(git + ["-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential", "push", "origin", "main"], check=True)
    L["spotify"] = datetime.now().isoformat(timespec="seconds"); save(); log("  GATO-CAST (Spotify) OK")


def main():
    yt = build("youtube", "v3", credentials=obtener_credenciales(), cache_discovery=False)
    # ---------- LARGO ----------
    if not L.get("youtube_id"):
        if ahora >= hora(L["publish_at_utc"]) - VENTANA:
            log("Subiendo LARGO…")
            r = subir(L, BASE / L["archivo"], {"titulo": L["titulo"], "descripcion": L["descripcion"], "tags": L["tags"], "tema": "Profesor Gato"})
            log("LARGO:", r["url"])
            if not DRY:
                yt.thumbnails().set(videoId=L["youtube_id"], media_body=MediaFileUpload(str(BASE / L["miniatura"]))).execute(); log("  miniatura OK")
                yt.captions().insert(part="snippet", body={"snippet": {"videoId": L["youtube_id"], "language": "es", "name": "Español", "isDraft": False}},
                                     media_body=MediaFileUpload(str(BASE / L["srt"]), mimetype="application/octet-stream")).execute(); log("  subtítulos OK")
                pl = next((p["id"] for p in yt.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", [])
                           if p["snippet"]["title"] == L["playlist"]), None)
                if not pl:
                    pl = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": L["playlist"], "description": L["playlist_desc"], "defaultLanguage": "es"},
                                                                            "status": {"privacyStatus": "public"}}).execute()["id"]
                yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": L["youtube_id"]}}}).execute()
                L["playlist_id"] = pl; save(); log("  playlist OK")
        else:
            log("Largo: todavía no toca (", L["publish_at_utc"], ")")
    if L.get("youtube_id") and not DRY:
        if asegurar_publico(yt, L):
            comentar(yt, L, L["comentario_fijado"], "comentario_id")
            try:
                spotify()
            except Exception as e:
                log("  Spotify falló:", e)
    # ---------- SHORTS ----------
    for S in META["shorts"]:
        if not L.get("url"):
            break
        if not S.get("youtube_id"):
            if ahora < hora(S["publish_at_utc"]) - VENTANA:
                continue
            log("Subiendo SHORT", S["id"])
            r = subir(S, BASE / S["archivo"], {"titulo": S["titulo"], "descripcion": S["descripcion"].replace("{URL_LARGO}", L["url"]), "tags": S["tags"], "tema": "Profesor Gato"})
            log("SHORT", S["id"], r["url"], "→", S["publish_at_utc"])
        if S.get("youtube_id") and not DRY and asegurar_publico(yt, S):
            comentar(yt, S, S["comentario"].replace("{URL_LARGO}", L["url"]), "comentario_id")
    log("fin de corrida")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("ERROR:\n" + traceback.format_exc()); sys.exit(1)
