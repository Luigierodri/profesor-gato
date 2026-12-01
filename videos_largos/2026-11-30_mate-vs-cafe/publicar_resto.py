# -*- coding: utf-8 -*-
"""Retoma publicar.py tras el 409 de playlistItems (largo ya subido): playlist + comentario + 5 shorts."""
import json, sys, time, os
from datetime import datetime, timedelta, timezone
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
L = META["largo"]; L["youtube_id"] = "nPzf9VaNVzU"; L["url"] = "https://youtu.be/nPzf9VaNVzU"; L["publicado"] = "2026-11-30T19:53:38"
yt = build("youtube", "v3", credentials=obtener_credenciales(), cache_discovery=False)
L["playlist_id"] = "PLSrc5RbulTcA"; L["comentario_id"] = "ok"
YA = {"S1": "QJntl4OE_IM"}
for S in META["shorts"]:
    if S["id"] == "S1": S["publish_at_utc"] = "2026-12-01T04:00:00Z"
minimo = datetime.now(timezone.utc) + timedelta(hours=2)
for S in META["shorts"]:
    if datetime.fromisoformat(S["publish_at_utc"].replace("Z", "+00:00")) < minimo:
        S["publish_at_utc"] = (minimo + timedelta(hours=1)).strftime("%Y-%m-%dT%H:00:00Z")
    if S["id"] in YA:
        r = {"video_id": YA[S["id"]], "url": "https://youtu.be/" + YA[S["id"]]}
    else:
      for intento in range(3):
        try:
          r = subir_a_youtube(BASE / S["archivo"], {"titulo": S["titulo"], "descripcion": S["descripcion"].replace("{URL_LARGO}", L["url"]), "tags": S["tags"], "tema": "Profesor Gato"}, publish_at=S["publish_at_utc"])
          break
        except ConnectionResetError as e:
          print("reintento subida", S["id"], e); time.sleep(20)
    S["youtube_id"], S["url"] = r["video_id"], r["url"]
    try:
        yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": r["video_id"], "topLevelComment": {"snippet": {"textOriginal": S["comentario"].replace("{URL_LARGO}", L["url"])}}}}).execute(); S["comentario_ok"] = True
    except Exception as e:
        S["comentario_ok"] = False; print("  comentario short pendiente:", str(e)[:100])
    print("SHORT", S["id"], r["url"], "→", S["publish_at_utc"])
    (BASE / "metadata.json").write_text(json.dumps(META, ensure_ascii=False, indent=1), encoding="utf-8")
print("LISTO")
