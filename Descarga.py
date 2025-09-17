import yt_dlp
import shutil
import re

# --- Configuración ---
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) " \
             "AppleWebKit/537.36 (KHTML, like Gecko) " \
             "Chrome/140.0.0.0 Safari/537.36"

def es_url_valida(url: str) -> bool:
    """Verifica si la URL tiene formato de YouTube."""
    patron = r'(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+'
    return re.match(patron, url) is not None

def detectar_ffmpeg() -> bool:
    """Revisa si ffmpeg está instalado en el sistema."""
    return shutil.which("ffmpeg") is not None

def progreso_descarga(d):
    """Muestra el progreso en la consola."""
    if d['status'] == 'downloading':
        print(f"\r⬇️ Descargando: {d['_percent_str']} | {d['_speed_str']} | ETA: {d['_eta_str']}", end="")
    elif d['status'] == 'finished':
        print("\n📦 Descarga finalizada, procesando archivo...")

def descargar_video(url: str, solo_audio: bool = False):
    """Descarga un video o audio de YouTube con fallback en caso de error."""
    tiene_ffmpeg = detectar_ffmpeg()

    # Opciones generales
    opciones_base = {
        'outtmpl': '%(title)s.%(ext)s',
        'progress_hooks': [progreso_descarga],
        'user_agent': USER_AGENT,
        'retries': 10,
        'fragment_retries': 10,
        'file_access_retries': 5,
        'sleep_interval': 2,
        'max_sleep_interval': 5,
        'http_chunk_size': 10485760,  # 10 MB
        'nocheckcertificate': True
    }

    if solo_audio:
        opciones = {
            **opciones_base,
            'format': 'bestaudio/best',
            'merge_output_format': 'mp3' if tiene_ffmpeg else None
        }
    else:
        opciones = {
            **opciones_base,
            'format': 'bestvideo+bestaudio/best' if tiene_ffmpeg else 'mp4',
            'merge_output_format': 'mp4' if tiene_ffmpeg else None
        }

    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            ydl.download([url])
        print("\n✅ ¡Descarga completada con éxito!")

    except Exception as e:
        print(f"\n⚠️ Error en descarga de alta calidad: {e}")
        print("🔄 Intentando con formato 18 (video+audio 360p)...")

        fallback = {
            **opciones_base,
            'format': '18'
        }

        with yt_dlp.YoutubeDL(fallback) as ydl:
            ydl.download([url])
        print("\n✅ ¡Descarga completada en modo fallback (360p)!")

if __name__ == "__main__":
    url = input("Introduce la URL del video de YouTube: ").strip()

    if not es_url_valida(url):
        print("⚠️ URL inválida. Por favor introduce una URL de YouTube válida.")
    else:
        opcion = input("¿Quieres solo el audio? (s/n): ").strip().lower()
        descargar_video(url, solo_audio=(opcion == "s"))
