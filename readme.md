# Audio extraction

Tab 1:
```
python3 demo_backend.py
```

Tab 2:
```
curl -X POST "http://127.0.0.1:8000/video/extract-audio?filename=[INSERT_FILENAME_HERE]"
```

Environment variables:
- `S3_BUCKET`: S3 bucket to write to
- Others relating to S3
