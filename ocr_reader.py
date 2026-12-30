"""On-device photo OCR via a self-contained Streamlit component running Tesseract.js in the browser.

- Runs in the visitor's own browser (no external OCR API key, no account, no age gate, no shared OCR quota).
- Python only pre-processes image bytes (rotation fix, contrast boost, sharpening) with Pillow.
- The HTML/JS frontend is bundled right inside this file (no subfolder needed on GitHub) and unpacked
  to a local temp directory at import time for Streamlit's component server.
- Result is cached in st.session_state per image hash so it never re-OCRs on unrelated reruns.
"""

from __future__ import annotations

import base64
import hashlib
import io
import os
import tempfile
import zlib

import streamlit as st
import streamlit.components.v1 as components

_OCR_HTML_B85 = (
    "c-o~{-EP~+6~50?jJ-%mB@!jsRw7Hbx3(gqDRwu;##x})ZWkkRB#lFIh?$WT)$5`+y)Mx1RZ*aQjD4QGK>G;&W`?9l$#KvWh@;`~"
    "oHOV5J7;*Z_wx1V`nOkOGS^9b_UNSeVKl-|!Zan}oJz&?>Hb1bTm5}(E4_}{*&{-pl3Own?^}xhfv2+p)-qzUg{>jE!~2Pd)*wl!"
    "obhx(IzuuQscuba!sGRTcyHKDF!J`5*CcAKG)r0wjwMZ1OEJl(Lo%V^yO|V=G#U^s@gk#=rFuw05eqpWUyKjN{mYI!E?7yLkz1@t"
    "jWOmaqp~%VG~!_PyNA7q&6-5cCKM0H&EtdS!O`<(C+HqE^6lPnvwPSnwmXf+(22Dc4oEk9Pn3vxbdQk3evP<gj$J759A)rJMx)3&"
    "t9t+$b`Qi>eJNJ(R>V~nQ@CduGtkqR&(ao$b08vw`b-YV%|dBDUAIEG6I%lUzl5wcVS2?_IwUii;ebw-$05*M#|*Nq`&W$5=HPkJ"
    "DFTA{F@z`R_a#d<zP;>T_AZZe5m~6W1@u29;QU4Z;_^HfFrg9x<^`|Otr{ff$6oW`uz7R<FT#o24m>_SHe6!K<TMtm0h#kCGUgTu"
    "W-KNhBirQKM`Cr*!y)-!C+L`StbS7-#}x&;ozCMSS@B5EVcFy1gBf+)u?h7>|Drd#e2&Fo|KjE4$4#)Q%rzHK+8zPl9Vo)6V!1X-"
    "Q@v1y#|!_yIIj73bn&t`?hdUwty1yeu$K#A(zv_~=jgn5-rJ6t6=<pFJk>h~9@Y*#J~}_V=ob!eX@N9*?y~Hpox{ROJ4X*w{rHLa"
    "l7ul;>U7`K=e_}s>L#+@?qL^MoEF<QW%mh>isjjV{`t3G$hVNaCRz}Q1<B?DOOcYbSV$7FB@Y=CftY(FB7>bgvpDNK-VmO&q0hEn"
    "$k+X|>V`=WC%~@G9M`?PE_#kQU!Pq`2Jk}Z=UN*Bm<)p8UI```#^j&>O0FbdQq9N{nq-KcWQ=_H)6Yb+_nL6!93f5Y2}e>z%sFEM"
    "zXC)9a>=FAWT6;|#43#ijTF&y<^(w<i2uiKM>PsfiXRn9p6Rnk{&bOsCRzQ4MOUB>B-(m8h0t)3pay~&)8m+#<;D6{<a_45XOYm+"
    "8vuEL9Iva?&THcbPjEC<E}JP2Gg%VD1E!d10(a{-no7;0--rn~(?uK)t1rR2`$jI()Wq_XOlgd&HR1|4kxVFkE#7E&H;K9S^*Uos"
    "f_O>V$orGiH&I5y>&XoZb%3}7>it^;wPgL8DMe?@G`|Hz7(oO3Ke@{VlAnGew|9BRS@9G>4qTHAj2gKBA15`5_tZJ-&S<->B;1)V"
    "2cbwZkwS#6HgxA(LNopylgc7im$>sDkbr^VQqqL|+JcgmP~y{3-||--2J$N@W)jN!S<|L=-BC-p>1(RzK|<gAoo2q~sSlXWpDZ-{"
    "S)*vxCjSD9Nr8jdQ%HG6yvLq<kAw@%K_k~gw_o!q@tqz;DsEAmr_!0FC8oZvVFr^l)P7-v5thfMeAz(p>4i*D-y-3P1+ZSkOSVhs"
    "6w0YnwkkL_b(ynbc3~!!ien4!Eo7{q@%Q;AA>Lf;Oby!YFiL|P6|tBvWsox6PP3$~i<9x{S3Q7%(v>}U9s6E$SJ)!W-pv9e&u2@R"
    "qTb^5XKIv-`(c<bOqufNJq+&@TV<HETz`Z3`5RBUAQ}3zQ|quGX6a1NL6LjaH?AK`DWva>#3GJJDs%~|8%%vY`nCXfGMcmS9dH>_"
    "8*CwMb1*g$KSqQk<7mbL4;h<B*LC7*=u{QULWtEYhclF$#b>WEEO}I*WJsL;-@}$?&wi-B6i(AqQU!Ffop0nz^3hZzgN^H;Y+X1r"
    "zS)+3KY3}AnH2(>Wh{+Ga~?;&D$OZev5{am?i#yQH{~f;^Vey}{2MWO6*VztuZ^wM0<3}g=_#?4MHM>Pb-cF(dGT$-y+x1*@o!Xs"
    "=yx<;FbjbZ)%4mzxObyOioK<IHz>5N+D6qn4L24-0Vw731Ymyg{HR%IzcH^+5&dA#zBDVhFxJ-l+&yMjd*Hp6n-=8uOcED$legS0"
    "aP-Py&G6cR#7;dJcf2CLRnR{~bNWg+YFk7iZMkvImJ=!wBd%dCv%{6gHO`_d%Jnwz7G%aV&Ix;;a6(<7?g2C!+heV07TKXo8D^v8"
    "oTkxAa<gt{(oD|fJh!bQ<Sk-dDtZl|55+9Sgk1@z2NO+>lob+-+05Kt%3?~YSmg{$$de~_8W2;G1X-@T4Y!vrk_nSuohfH4ZWorY"
    "(8gG0g1Ey{cg#T#U9xi6Q}V*NstEN8_Z@{0iliQO;(@Kwr)v_>#2c>nR<O+0I$@}`2leT8w)Md!vSK5Oz$-^@uL0-db`6|p|2}9p"
    "4ZNNKyR>)<2$Cb*zx;+(r549J9@W>y>TWCQc04~Neja@U%B=ze0$Y!^cpU83w*VASSxcU5GP-U&rXTMmU}leu%`_Myv#qNQdw>rK"
    "fTi~D)U$TO+;7o^{0kvsM$<;#-i)m-Xcc=uQqv#)@n>>X-d%{9647H>S<t&Ed~1;8M~)kFzTtubvm)s1xk+!}d{sE`j)YW)bK;|&"
    "G(H70AO8NYfB*8AidMMH*fz95nPPgg7preDlN!D}IY7EgSU&>rj>Iv_n4sY&NZd$`cvYVU=Be>Hu5kJmzVNWJJA?o6=#2x57Ls>w"
    "d~g~sVa!*Uni!h2@8yg*sYDmHtPk8~N?=Qyiko?O&-RoYa2%p~!d_myI+hyZD6sbwi!qzVh>J;7gQfrP5>c%<e3P)#QeYSMT2v?C"
    "iD_fzZD4`-$I0`fI>il-3JMpkY8x@^hy!T0r$)<Gv==u%l>Q*?HooCW``N;6F*7UT;*Jw`r0g~++t2eRyxRfp=V@%l1>E|K!oyv>"
    "+J@FDt{7B#o7s_s=ASF@&o)0>WzeMp7k8Vq!`@xPU==>D<X;a?+WCi|w)?pJU(ERmSO"
)


def _prepare_frontend_dir() -> str:
    html_bytes = zlib.decompress(base64.b85decode(_OCR_HTML_B85.encode("ascii")))
    target_dir = os.path.join(tempfile.gettempdir(), "asb_ocr_frontend")
    os.makedirs(target_dir, exist_ok=True)
    target_file = os.path.join(target_dir, "index.html")
    existing = None
    if os.path.exists(target_file):
        try:
            with open(target_file, "rb") as f:
                existing = f.read()
        except OSError:
            existing = None
    if existing != html_bytes:
        with open(target_file, "wb") as f:
            f.write(html_bytes)
    return target_dir


_FRONTEND_DIR = _prepare_frontend_dir()
_ocr_component = components.declare_component("asb_ocr_reader", path=_FRONTEND_DIR)


def preprocess_image_for_ocr(raw_bytes: bytes, max_side: int = 1600) -> bytes:
    """Prepare clean grayscale JPEG bytes for OCR (fixes phone rotation & boosts contrast)."""
    from PIL import Image, ImageFilter, ImageOps

    img = Image.open(io.BytesIO(raw_bytes))
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    w, h = img.size
    scale = min(1.0, max_side / max(w, h)) if max(w, h) > max_side else 1.0
    # Upscale small images slightly so tiny handwriting is clearer
    if max(w, h) < 1100:
        scale = min(2.2, 1400 / max(w, h))
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    gray = ImageOps.grayscale(img)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = gray.filter(ImageFilter.SHARPEN)
    buf = io.BytesIO()
    gray.save(buf, format="JPEG", quality=88)
    return buf.getvalue()


def get_photo_ocr_text(image_bytes: bytes, slot: str) -> tuple[str, str, str]:
    """Return (status, text, job_id) for an uploaded photo.

    status is one of: 'empty', 'error', 'reading', 'done'.
    """
    if not image_bytes:
        return "empty", "", ""

    try:
        clean_jpeg = preprocess_image_for_ocr(image_bytes)
    except Exception as e:
        return "error", f"Could not open image: {e}", ""

    job_id = hashlib.sha256(clean_jpeg).hexdigest()[:22]
    cache: dict = st.session_state.setdefault("_ocr_cache", {})

    # Always render the component so its progress / completion card stays visible on reruns.
    data_url = "data:image/jpeg;base64," + base64.b64encode(clean_jpeg).decode("ascii")
    ret = _ocr_component(image_b64=data_url, job_id=job_id, default=None, key=f"asb_ocr_{slot}_{job_id}")

    if isinstance(ret, dict) and ret.get("job_id") == job_id:
        status = ret.get("status")
        if status == "done":
            text = (ret.get("text") or "").strip()
            cache[job_id] = {"status": "done", "text": text}
            return "done", text, job_id
        err_msg = ret.get("error") or "Could not read this photo automatically."
        cache[job_id] = {"status": "error", "error": err_msg}
        return "error", err_msg, job_id

    if job_id in cache:
        cached = cache[job_id]
        if cached.get("status") == "done":
            return "done", cached.get("text", ""), job_id
        return "error", cached.get("error") or "OCR failed.", job_id

    return "reading", "", job_id
