// Guards for handing a file someone else supplied to ffmpeg / ffprobe.

// "%d" and friends make ffmpeg's image2 reader or writer use other files than
// the one named.
const PATTERN_IMAGE2_EXPANDS = /%\d*[d%*?[\]{}]/;

// Containers and still formats only. A playlist or script format (hls, dash,
// concat) dressed up as media would make ffmpeg open other files or URLs.
const MEDIA_FORMATS = [
  "mov,matroska,webm,avi,flv,mpeg,mpegts,mpegvideo,h264,hevc,ivf,mxf,asf,ogg",
  "wav,w64,mp3,flac,aac,aiff,caf,amr,ac3,eac3,dts,yuv4mpegpipe",
  "gif,apng,image2,png_pipe,jpeg_pipe,webp_pipe,bmp_pipe,tiff_pipe,svg_pipe",
  "exr_pipe,psd_pipe,qoi_pipe,hdr_pipe,dpx_pipe,jpegxl_pipe",
  "ico,mjpeg,au,ape,wv,tta,ppm_pipe,pgm_pipe,pbm_pipe,pam_pipe",
].join(",");

export function assertLiteralMediaPath(path) {
  if (!PATTERN_IMAGE2_EXPANDS.test(path)) return;
  const name = path.split(/[\\/]/).pop();
  throw new Error(
    `refused media path "${name}": ffmpeg would read "%" as a pattern of other files. Rename the file.`,
  );
}

/** Options that go before `-i <path>` (or before ffprobe's file argument). */
export function literalInputArgs(path) {
  assertLiteralMediaPath(path);
  return ["-protocol_whitelist", "file,pipe", "-format_whitelist", MEDIA_FORMATS];
}
