# -*- coding: utf-8 -*-
"""
ربات موزیک کال سروش پلاس - نسخه مستقل (بدون CRM) - v4
برای اجرا روی Termux یا هر لینوکس/کامپیوتر.

لازم داری: فایل selfbot.session کنار همین فایل (یا توی همون پوشه‌ای که اجرا می‌کنی).

دستورات (از اکانت اصلی، توی پی‌وی اکانت ربات):
    پیوستن <لینک گروه> | ورود <لینک کال> | لیست | اجرا [شماره] [تکرار] | پخش همه | توقف
    صدا <0.5 تا 10> | حذف <شماره‌ها یا همه> | خروج | راهنما
    فایل صوتی بفرست تا ذخیره بشه.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------- تنظیمات ----------------
os.environ.setdefault("MUSIC_BOT_PHONE", "+989034789951")   # شماره اکانت ربات
os.environ.setdefault("MUSIC_OWNER_ID", "71322011")         # آیدی عددی اکانت اصلی
os.environ.setdefault("MUSIC_GAIN", "3")                    # ضریب پیش‌فرض صدا
# -----------------------------------------


MUSIC_SESSION_B64 = """
eNrt3G9MG2UcB/Dn2tJ22NKRzMHCyK4qBDZGhIHLcIQ/k7BlRF1hick057Ee66V/7ri7GnDabaUFX7A3W5YJ888SY4
qSuYjJdJmJGrMX6sQZl6WFREJwagIzG3thRXBeC6RFCo3JYiL5fnLlnrv75Xju2x8vnjSl+UATr3B0myC5WYXeQdYT
iiK1NE0IMakvA0nIUF+6pGOKpGcipf5as/lZos8cIZahLJ/5uYfGzHnqAQAAAADAA+XX6A05BQVUV6PCtro4r2hnFY
6RFfVn8tiwx9ZQ19JAt9TVNzXQyVfookw6Bd5O8x6FO8JJtCjxblbqpJ1cZ0nKWlGRF4tTF7SnK4hNZ/UKmWtfLFh2
vdi/S2fIsVqpQHU8BJnzKEwbrw4So4wlASTOr/D4bnslY+ePcLJCt7qE1tRzit2AkfmX00xd6RTTVCTCTn3dwcqO1S
uS3qOixNxLElMsiU+jeHl2OzL0OY1WivAeO9cht7vUdRLDehUhfswkgmLKEmO92njGePc9qjXk5OdTgU3x4NUCXuHj
+cf3uiWhL559AB2XHAjtERTa43W5Upd6ZU7ysG6OVrgOZYXwHIInzTuU5g7J/ZuiPcs08ylVLrSnLPOCR17ca//Rmv
NnV0jJfpj5N0GpD/8SJzGs3S6p910tA0FSVo9AbQoHo/6iVf4gFNbJCV6FSdfPiltkltxueWZNlD4nL49qjyemPkIs
k4WdZkleCyfposVBimyKzbGFvGWWqBsAAAAAAAAArEEao4bE1/9Z40TdAAAAAAAAAP6//Ju1RlKmCZhMJt69ff5T/1
JZdHnlUl6irtii0VpfX4/NcXhb5eNnTh59Yt+V88XB94RZNvdX/8HHKkNTg7YbRdGREz9dvLlvkNJN2YbF5q/uHv+l
ceMPX1/belMYmzUPvjBhvf/n82Mff15473TXqT1fzA290nfV2v/G+P7ft3SfFCoK3ty5f/L6lmlf3dFXD+VPVE/f80
51DTxz6Nu55gMD41y18b7zzIYP//o09GLVbzXl9UMzLbn9ocmKpy70RmtErfx6YVPwdvnGRwbKnjyRfenL8uqDUzXv
ZP1YbxVvXX//u1xW8Pc7xG+03dnRDd9PnP9s80zVCHVnk9HiYG8Pb/9k69Wn+Znjbce23di781LdnK/g2uVglS/8sO
3Yuoq9k7H1v8ZylljOWgbQLAAAAAAAAAD/KQsxxL9rr9Pu6vjDWdgTbO67dbfTQPTFGZzuXd254dOvaTQS62hlJUZ2
sA7ezpOfG7N314Q/Gu0NX6TDlyOB0V46fCF2HOmODT8IhyLBSHekhw6HRnvvvH3qrdh9Y+t/sh6BAwAAAAAAAKxlmV
j/AwAAAAAAAKx58///b5qoGwAAAAAAAACsGSaiJxqjbl3WbmdhT+BvyeQjzg==
"""


def run_music_bot():
    """ربات موزیک کال سروش‌پلاس (SplusLib) در یک رشته‌ی جدا.
    هر خطایی اینجا فقط لاگ می‌شود و هیچ‌وقت CRM را متوقف نمی‌کند.
    پیش‌نیاز: فایل selfbot.session (یک بار روی گوشی/کامپیوتر لاگین کن و کنار همین فایل بگذار)
    و نصب بودن spluslib و livekit (requirements.txt)."""
    try:
        import asyncio, glob, shutil, subprocess, sys
        phone = os.getenv("MUSIC_BOT_PHONE")
        owner_id = int(os.getenv("MUSIC_OWNER_ID") or 0)
        if not phone or not owner_id:
            return log("music bot: no phone/owner id, skipped")

        if MUSIC_SESSION_B64:
            sp = os.path.join(HERE, "selfbot.session")
            if not os.path.exists(sp):
                try:
                    import base64, zlib
                    raw = base64.b64decode("".join(MUSIC_SESSION_B64.split()))
                    try:
                        raw = zlib.decompress(raw)
                    except Exception:
                        pass
                    with open(sp, "wb") as fh:
                        fh.write(raw)
                    log("music bot: session restored from the embedded copy")
                except Exception as e:
                    log("music bot: could not restore embedded session:", repr(e))

        here_file = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
        sess_dir = None
        for d in (HERE, os.getcwd(), here_file):
            if d and os.path.exists(os.path.join(d, "selfbot.session")):
                sess_dir = d
                break
        if not sess_dir:
            return log("music bot: selfbot.session not found, skipped "
                       "(یک بار روی گوشی لاگین کن و فایل selfbot.session را آپلود کن)")
        try:
            from spluslib import SplusClient, errors
            from spluslib.call_audio import CallAudioSession
        except Exception:
            log("music bot: installing packages (first run, may take a few minutes)...")
            pkgs = ["spluslib", "livekit", "pyaes", "rsa", "pysocks", "imageio-ffmpeg"]
            libs = os.path.join(HERE, "libs")
            attempts = [
                [sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", "--user"] + pkgs,
                [sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir"] + pkgs,
                [sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", "--target", libs] + pkgs,
                [sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", "--user",
                 "--break-system-packages"] + pkgs,
            ]
            installed = False
            for cmd_ in attempts:
                try:
                    subprocess.check_call(cmd_)
                    installed = True
                    break
                except Exception as e:
                    log("music bot: pip attempt failed:", repr(e)[:120])
                    if cmd_ is attempts[0]:
                        try:
                            subprocess.call([sys.executable, "-m", "ensurepip", "--user"],
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        except Exception:
                            pass
            if not installed:
                return log("music bot: could not install packages, skipped")
            try:
                import site, importlib
                importlib.invalidate_caches()
                for extra in (site.getusersitepackages(), libs):
                    if extra and os.path.isdir(extra) and extra not in sys.path:
                        sys.path.append(extra)
                from spluslib import SplusClient, errors
                from spluslib.call_audio import CallAudioSession
            except Exception as e:
                return log("music bot: installed but could not import spluslib/livekit, skipped:", repr(e))

        # ---- ffmpeg ----
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            try:
                import imageio_ffmpeg
                exe = imageio_ffmpeg.get_ffmpeg_exe()
                folder = os.path.join(HERE, "ffbin")
                os.makedirs(folder, exist_ok=True)
                target = os.path.join(folder, "ffmpeg")
                if not os.path.exists(target):
                    try:
                        os.symlink(exe, target)
                    except Exception:
                        shutil.copy(exe, target)
                    os.chmod(target, 0o755)
                os.environ["PATH"] = folder + os.pathsep + os.environ.get("PATH", "")
                ffmpeg = target
            except Exception as e:
                log("music bot: ffmpeg not available:", repr(e))
        log("music bot: ffmpeg =", ffmpeg or "NOT FOUND")

        LIB = os.path.join(HERE, "music")
        CACHE = os.path.join(HERE, "music_cache")
        os.makedirs(LIB, exist_ok=True)
        os.makedirs(CACHE, exist_ok=True)
        try:
            gain0 = float(os.getenv("MUSIC_GAIN") or 3)
        except ValueError:
            gain0 = 3.0
        st = {"call": None, "session": None, "gain": gain0, "task": None}
        renders = {}
        AUDIO_EXT = (".mp3", ".m4a", ".ogg", ".opus", ".wav", ".flac", ".aac", ".wma")
        HELP = ("دستورات:\nپیوستن <لینک گروه>\nورود <لینک کال>\nلیست\nاجرا [شماره]\nتوقف\n"
                "اجرا <شماره> تکرار  (تکرار یک آهنگ تا «توقف»)\nپخش همه  (همه آهنگ‌ها پشت سر هم، دوباره از اول، تا «توقف»)\n"
                "صدا <0.5 تا 10>\nحذف <شماره‌ها> یا حذف همه\nخروج\nفایل صوتی بفرست تا ذخیره بشه.")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        client = SplusClient(os.path.join(sess_dir, "selfbot"))

        def tracks():
            fs = [os.path.join(LIB, f) for f in os.listdir(LIB)]
            return sorted([p for p in fs if os.path.isfile(p)], key=os.path.getmtime)

        def audio_filter(g):
            # مسترینگ «بلند ولی بدون پارگی»: کمپرسور قوی + نرمال‌سازی حدود -9 LUFS + لیمیتر
            return ("volume=%s,acompressor=threshold=0.03:ratio=10:attack=3:release=50:makeup=8,"
                    "loudnorm=I=-9:TP=-1:LRA=5,alimiter=limit=0.98" % g)

        def render_path(path):
            return os.path.join(CACHE, "%s__v2_%s.flac" % (os.path.basename(path), st["gain"]))

        def _ff(path, out, gain):
            r = subprocess.run(
                [ffmpeg, "-y", "-i", path, "-vn", "-af", audio_filter(gain),
                 "-ar", "48000", "-ac", "2", "-c:a", "flac", out],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            ok = r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 1000
            if not ok and os.path.exists(out):
                os.remove(out)
            return ok

        def prune_cache(keep, n=3):
            # دیسک رایگان کمه؛ فقط ۳ فایل آماده‌ی آخر رو نگه می‌داره
            try:
                fs = sorted(glob.glob(os.path.join(CACHE, "*")), key=os.path.getmtime, reverse=True)
                for f in fs[n:]:
                    if f != keep:
                        os.remove(f)
            except Exception:
                pass

        async def prepare(path):
            if not ffmpeg:
                return path
            out = render_path(path)
            if os.path.exists(out):
                return out
            fut = renders.get(out)
            if fut is None:
                fut = asyncio.ensure_future(loop.run_in_executor(None, _ff, path, out, st["gain"]))
                renders[out] = fut
            ok = await fut
            renders.pop(out, None)
            if ok:
                prune_cache(out)
            return out if ok else path

        def prepare_bg(path):
            async def _go():
                try:
                    await prepare(path)
                except Exception as e:
                    log("music bot prepare error:", repr(e))
            asyncio.ensure_future(_go())

        def delete_track(path):
            try:
                os.remove(path)
            except Exception:
                pass
            for f in glob.glob(os.path.join(CACHE, glob.escape(os.path.basename(path)) + "__*")):
                try:
                    os.remove(f)
                except Exception:
                    pass

        def cancel_task():
            t = st.get("task")
            st["task"] = None
            if t is not None and not t.done():
                t.cancel()

        async def play_all_loop():
            """همه آهنگ‌ها به ترتیب، بعد از آخری دوباره از اول، تا وقتی «توقف» بدی."""
            try:
                while st["session"]:
                    lst = tracks()
                    if not lst:
                        break
                    for i, p in enumerate(lst):
                        if not st["session"]:
                            return
                        path = await prepare(p)
                        if len(lst) > 1:
                            prepare_bg(lst[(i + 1) % len(lst)])   # آهنگ بعدی از قبل آماده می‌شه
                        log("music bot: playing", os.path.basename(p))
                        await st["session"].play(path)
                        await st["session"].wait_until_done()
            except asyncio.CancelledError:
                raise
            except Exception as e:
                log("music bot: play-all stopped:", repr(e))

        async def do_leave():
            cancel_task()
            s, c = st["session"], st["call"]
            st["session"] = st["call"] = None
            if s:
                try:
                    await s.disconnect()
                except Exception:
                    pass
            if c:
                try:
                    await client.leave_group_call(slug=c.get("slug"))
                except Exception:
                    pass

        async def do_join(target):
            await do_leave()
            if target.startswith("http"):
                call = await client.join_group_call(meet_link=target, muted=False)
            else:
                call = await client.join_group_call(slug=target, muted=False)
            s = CallAudioSession()
            await s.connect(call["url"], call["token"])
            st["call"], st["session"] = call, s

        def is_audio(msg):
            f = getattr(msg, "file", None)
            if f is None:
                return False
            mime = (getattr(f, "mime_type", "") or "").lower()
            name = (getattr(f, "name", "") or "").lower()
            return mime.startswith("audio") or name.endswith(AUDIO_EXT)

        @client.on_message(incoming=True, from_users=[owner_id])
        async def on_owner(event):
            if not event.is_private:
                return
            msg = event.message
            if is_audio(msg):
                try:
                    path = await msg.download_media(file=LIB + os.sep)
                    await event.reply("ذخیره شد ✅ شماره %d\n%s" % (len(tracks()), os.path.basename(str(path))))
                    prepare_bg(str(path))
                except Exception as e:
                    await event.reply("خطا در ذخیره: %s" % e)
                return
            text = (event.raw_text or "").strip()
            if not text:
                return
            cmd, _, arg = text.partition(" ")
            arg = arg.strip()
            try:
                if cmd == "راهنما":
                    await event.reply(HELP)
                elif cmd == "پیوستن":
                    if not arg:
                        return await event.reply("لینک دعوت گروه رو بعد از «پیوستن» بنویس")
                    try:
                        await client.join_group_by_invite(arg)
                    except errors.UserAlreadyInChatError:
                        return await event.reply("من از قبل توی این گروه هستم ✅")
                    except errors.SplusError:
                        await client.join_group_by_invite(arg.rstrip("/").split("/")[-1].lstrip("+"))
                    await event.reply("وارد گروه شدم ✅")
                elif cmd == "ورود":
                    if not arg:
                        return await event.reply("لینک کال رو بعد از «ورود» بنویس")
                    await do_join(arg)
                    await event.reply("وارد کال شدم ✅")
                elif cmd == "لیست":
                    t = tracks()
                    if not t:
                        return await event.reply("لیست خالیه")
                    await event.reply("\n".join("%d. %s" % (i + 1, os.path.basename(p)) for i, p in enumerate(t)))
                elif cmd == "اجرا":
                    if not st["session"]:
                        return await event.reply("اول بنویس: ورود <لینک کال>")
                    t = tracks()
                    if not t:
                        return await event.reply("اول یه فایل صوتی بفرست")
                    toks = arg.split()
                    repeat = "تکرار" in toks
                    nums = [x for x in toks if x.isdigit()]
                    idx = int(nums[0]) - 1 if nums else len(t) - 1
                    if idx < 0 or idx >= len(t):
                        return await event.reply("شماره اشتباهه. «لیست» رو بزن")
                    cancel_task()
                    if ffmpeg and not os.path.exists(render_path(t[idx])):
                        await event.reply("⏳ دارم آماده می‌کنم...")
                    path = await prepare(t[idx])
                    await st["session"].play(path, loop=repeat)
                    if repeat:
                        await event.reply("🔁 تکرار: %s\n(تا «توقف» نگی ادامه داره)" % os.path.basename(t[idx]))
                    else:
                        await event.reply("▶️ پخش: %s" % os.path.basename(t[idx]))

                elif cmd == "پخش" and arg.split()[:1] == ["همه"]:
                    if not st["session"]:
                        return await event.reply("اول بنویس: ورود <لینک کال>")
                    t = tracks()
                    if not t:
                        return await event.reply("اول یه فایل صوتی بفرست")
                    cancel_task()
                    st["task"] = asyncio.ensure_future(play_all_loop())
                    await event.reply("▶️ پخش همه (%d آهنگ) به ترتیب و تکراری\n(تا «توقف» نگی ادامه داره)" % len(t))

                elif cmd == "توقف":
                    cancel_task()
                    if st["session"]:
                        await st["session"].stop()
                    await event.reply("⏹ متوقف شد")
                elif cmd == "صدا":
                    st["gain"] = round(max(0.5, min(10.0, float(arg))), 2)
                    t = tracks()
                    if t:
                        prepare_bg(t[-1])
                    await event.reply("🔊 ضریب صدا: %s\n(برای هر آهنگ، بار اول بعد از تغییر صدا چند ثانیه آماده‌سازی داره)" % st["gain"])
                elif cmd == "حذف":
                    t = tracks()
                    if not t:
                        return await event.reply("لیست خالیه")
                    if arg == "همه":
                        targets = t
                    else:
                        nums = sorted(set(int(x) for x in arg.split()))
                        if not nums:
                            return await event.reply("شماره بده. مثلاً: حذف 2")
                        bad = [n for n in nums if n < 1 or n > len(t)]
                        if bad:
                            return await event.reply("شماره اشتباه: %s. «لیست» رو بزن" % bad)
                        targets = [t[n - 1] for n in nums]
                    for p in targets:
                        delete_track(p)
                    await event.reply("🗑 %d آهنگ حذف شد" % len(targets))
                elif cmd == "خروج":
                    await do_leave()
                    await event.reply("از کال خارج شدم 👋")
            except errors.SplusError as e:
                await event.reply("خطا: %s (%s)" % (e, getattr(e, "original", "")))
            except ValueError:
                await event.reply("ورودی نامعتبره")
            except Exception as e:
                await event.reply("خطا: %s" % e)

        @client.on_message(incoming=True)
        async def _log_any(event):
            # فقط برای عیب‌یابی: آیدی فرستنده‌ی پیام‌های پی‌وی رو توی لاگ می‌نویسه
            try:
                if event.is_private:
                    log("music bot: private message from id =", event.sender_id,
                        "| expected owner id =", owner_id,
                        "| MATCH" if event.sender_id == owner_id else "| NO MATCH")
            except Exception:
                pass

        def _no_interactive_login():
            raise RuntimeError("selfbot.session معتبر نیست؛ دوباره روی گوشی لاگین کن و فایل جدید را آپلود کن")

        async def amain():
            await client.start(phone, code_callback=_no_interactive_login)
            try:
                me = await client.get_me()
                log("music bot: logged in as id =", me.get("id"), "| owner id =", owner_id)
            except Exception as e:
                log("music bot: get_me failed:", repr(e))
            log("music bot: running")
            await client.run_until_disconnected()

        loop.run_until_complete(amain())
    except Exception as e:
        log("music bot stopped:", repr(e))


if __name__ == "__main__":
    run_music_bot()
