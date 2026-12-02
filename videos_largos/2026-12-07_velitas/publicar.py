# -*- coding: utf-8 -*-
"""Publica "MATE vs CAFÉ" (SOLO tras el OK de Luigi):
  1) largo PÚBLICO ya (+ miniatura A + .srt + playlist + comentario para fijar)
  2) 5 shorts PROGRAMADOS (publishAt) con link al largo en descripción y comentario
  3) escribe metadata.json con IDs y URLs.
Uso:  python publicar.py dry   |   python publicar.py
"""
import json, sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
REPO = BASE.parent.parent
sys.path.insert(0, str(REPO))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
try:
    import truststore; truststore.inject_into_ssl()
except Exception:
    pass
import os
os.chdir(REPO)
from publisher import subir_a_youtube
from googleapiclient.http import MediaFileUpload

DRY = "dry" in sys.argv[1:]
META = json.loads((BASE / "metadata.json").read_text(encoding="utf-8"))


def main():
    L = META["largo"]
    mp4 = BASE / L["archivo"]
    assert mp4.exists(), mp4
    res = subir_a_youtube(mp4, {"titulo": L["titulo"], "descripcion": L["descripcion"], "tags": L["tags"], "tema": "Profesor Gato"}, dry_run=DRY,
                          publish_at=L.get("publish_at_utc"))
    vid, yt = res["video_id"], res.get("_youtube")
    L["youtube_id"], L["url"] = vid, res["url"]
    L["publicado"] = datetime.now().isoformat(timespec="seconds")
    print("LARGO:", res["url"])
    if yt:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(BASE / L["miniatura"]))).execute(); print("  miniatura OK")
        yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "es", "name": "Español", "isDraft": False}},
                             media_body=MediaFileUpload(str(BASE / L["srt"]), mimetype="application/octet-stream")).execute(); print("  subtítulos .srt OK")
        pl = None
        for p in yt.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", []):
            if p["snippet"]["title"] == L["playlist"]:
                pl = p["id"]
        if not pl:
            pl = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": L["playlist"], "description": L["playlist_desc"], "defaultLanguage": "es"},
                                                                    "status": {"privacyStatus": "public"}}).execute()["id"]
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        L["playlist_id"] = pl; print("  playlist OK", pl)
        try:
            c = yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": L["comentario_fijado"]}}}}).execute()
            L["comentario_id"] = c["id"]; print("  comentario OK (fijar en Studio)")
        except Exception as e:
            L["comentario_id"] = None; print("  comentario pendiente (video programado):", str(e)[:80])
    from datetime import timedelta, timezone
    minimo = datetime.now(timezone.utc) + timedelta(hours=3)
    for S in META["shorts"]:
        if datetime.fromisoformat(S["publish_at_utc"].replace("Z", "+00:00")) < minimo:   # S1: "unas horas después del largo"
            S["publish_at_utc"] = minimo.strftime("%Y-%m-%dT%H:00:00Z")
        desc = S["descripcion"].replace("{URL_LARGO}", L["url"])
        r = subir_a_youtube(BASE / S["archivo"], {"titulo": S["titulo"], "descripcion": desc, "tags": S["tags"], "tema": "Profesor Gato"},
                            dry_run=DRY, publish_at=S["publish_at_utc"])
        S["youtube_id"], S["url"] = r["video_id"], r["url"]
        if r.get("_youtube"):
            try:   # en un video programado (privado) la API puede rechazar el comentario
                r["_youtube"].commentThreads().insert(part="snippet", body={"snippet": {"videoId": r["video_id"], "topLevelComment": {"snippet": {
                    "textOriginal": S["comentario"].replace("{URL_LARGO}", L["url"])}}}}).execute()
                S["comentario_ok"] = True
            except Exception as e:
                S["comentario_ok"] = False; print("  comentario short pendiente:", str(e)[:120])
        print("SHORT", S["id"], r["url"], "→", S["publish_at_utc"])
        if not DRY:
            (BASE / "metadata.json").write_text(json.dumps(META, ensure_ascii=False, indent=1), encoding="utf-8")
    if not DRY:
        (BASE / "metadata.json").write_text(json.dumps(META, ensure_ascii=False, indent=1), encoding="utf-8")
    print("LISTO")


if __name__ == "__main__":
    main()
