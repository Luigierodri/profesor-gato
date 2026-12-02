# -*- coding: utf-8 -*-
"""Retoma publicar.py tras el 409 de playlistItems (largo ya subido BqbplZqN8Cg): playlist + 5 shorts programados."""
import json, sys, time, os
from pathlib import Path
BASE = Path(__file__).parent; REPO = BASE.parent.parent
sys.path.insert(0, str(REPO)); os.chdir(REPO)
sys.stdout.reconfigure(encoding="utf-8")
try:
    import truststore; truststore.inject_into_ssl()
except Exception: pass
from publisher import subir_a_youtube, obtener_credenciales
from googleapiclient.discovery import build
META = json.loads((BASE / "metadata.json").read_text(encoding="utf-8"))
L = META["largo"]; L["youtube_id"] = "BqbplZqN8Cg"; L["url"] = "https://youtu.be/BqbplZqN8Cg"
save = lambda: (BASE / "metadata.json").write_text(json.dumps(META, ensure_ascii=False, indent=1), encoding="utf-8")
yt = build("youtube", "v3", credentials=obtener_credenciales(), cache_discovery=False)
pls = [p for p in yt.playlists().list(part="snippet", mine=True, maxResults=50).execute()["items"] if p["snippet"]["title"] == L["playlist"]]
pl = pls[0]["id"]
ya = [i["snippet"]["resourceId"]["videoId"] for i in yt.playlistItems().list(part="snippet", playlistId=pl, maxResults=50).execute().get("items", [])]
if L["youtube_id"] not in ya:
    for i in range(6):
        try:
            yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": L["youtube_id"]}}}).execute(); break
        except Exception as e:
            print("reintento playlist", i, str(e)[:60]); time.sleep(15)
L["playlist_id"] = pl; save(); print("playlist OK", pl)
for S in META["shorts"]:
    if S.get("youtube_id"):
        continue
    r = None
    for intento in range(3):
        try:
            r = subir_a_youtube(BASE / S["archivo"], {"titulo": S["titulo"], "descripcion": S["descripcion"].replace("{URL_LARGO}", L["url"]), "tags": S["tags"], "tema": "Profesor Gato"}, publish_at=S["publish_at_utc"])
            break
        except ConnectionResetError as e:
            print("reintento subida", S["id"], e); time.sleep(20)
    S["youtube_id"], S["url"] = r["video_id"], r["url"]; save()
    print("SHORT", S["id"], r["url"], "→", S["publish_at_utc"])
print("LISTO")
