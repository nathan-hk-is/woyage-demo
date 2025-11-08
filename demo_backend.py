# Nathan Holmes-King
# 2025-11-07

import os
import tempfile
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, NoCredentialsError, ClientError
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from moviepy import VideoFileClip
import uvicorn

app = FastAPI()


@app.post('/video/extract-audio')
async def extract_audio(filename, start=0.0):

    suffix = Path(filename).suffix.lower()
    if suffix != '.mp4':
        raise HTTPException(status_code=400, detail='Video must be mp4.')

    base_stem = Path(filename).stem
    local_mp3_path = os.path.join(tempfile.gettempdir(), f'{base_stem}.mp3')

    # Extract audio
    try:
        clip = VideoFileClip(filename)
        subclip = clip.subclipped(start)
        audio = subclip.audio
        audio.write_audiofile(local_mp3_path)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'Audio extraction failed: {e!s}')

    # Upload to S3
    bucket = None
    s3_key = f'{base_stem}.mp3'
    try:
        bucket = os.getenv('S3_BUCKET')
        s3 = boto3.client('s3')
        s3.upload_file(
            local_mp3_path,
            bucket,
            s3_key,
            ExtraArgs={'ContentType': 'audio/mpeg'},
        )
    except (NoCredentialsError, BotoCoreError, ClientError) as e:
        raise HTTPException(status_code=502, detail=f'S3 upload failed: {e!s}')
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    https_url = f'https://{bucket}.s3.amazonaws.com/{s3_key}'
    s3_uri = f's3://{bucket}/{s3_key}'

    # Cleanup local temp files
    if os.path.exists(local_mp3_path):
        os.remove(local_mp3_path)

    return JSONResponse(
        content={
            'result': 'success',
            'message': 'Audio extracted.',
            'data': {
                'audio_path': s3_key
            },
        }
    )


if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)
