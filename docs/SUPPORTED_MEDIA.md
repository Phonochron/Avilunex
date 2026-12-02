# Supported media

Images accept JPEG and PNG, subject to 10 MB and four million decoded pixels in the default configuration. The API validates decoded content. The dashboard also checks extensions. EXIF orientation is reported and the original-coordinate boxes-only overlay is offered for normal orientation. Annotated server artifacts use the coordinates of the decoded image.

Video uploads require a readable MP4 container with a codec supported by the local decoder. Defaults are 100 MB, 120 seconds, four million pixels per frame, 3,600 decoded frames, and 600 samples. Some limits end an accepted video job with partial results. Short reads are reported separately from verified end-of-stream. A browser may be unable to preview a source that the backend can decode.

MOV, AVI, MKV, WebM and proprietary IMKH containers are outside the direct upload contract. An extension alone does not identify the container. For the verified IMKH sample, copying the existing video stream to a separate MP4 preserved all frames without re-encoding. Keep source and derivative separate and record provenance. For incompatible codecs, export a readable MP4 such as H.264.

Outputs can include the sampled annotated MP4 and an optional WebM derived from that export. Browser-compatible output requires FFmpeg with VP9 encoding. Source timestamps refer to the input stream, while playback uses the sampled export frame rate.

The model detects the `Chicken` class. Zero detections can be a valid result. It does not establish the absence of chickens. Visible counts, image-space density, and relative concentration remain dependent on the view.
