import yt_dlp

ydl_opts = {
    'cookiefile': 'cookies.txt'
}
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    print(ydl.cookiejar.filename)
    ydl.download([''])