# ConvertX

[ConvertX](https://convert.cbannister.xyz) is available on the internal gateway.
It uses anonymous browser sessions with separate conversion jobs, so no Pocket ID
client or application accounts are required for normal use.

Upload a legacy Word `.doc` file and select **PDF (LibreOffice)**. ConvertX also
offers conversions for images, audio, video, ebooks, and other document formats.

Uploads, outputs, and the job database use temporary pod storage. Every hour,
ConvertX removes jobs older than one hour. Pod replacement clears all jobs.
