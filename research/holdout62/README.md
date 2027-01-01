# Frozen fixtures for issue 62

Released after the planner freeze at 483fd24. This is the original ZIP encoded as text for transport. From this directory run

```sh
base64 -d archive.zip.b64 > holdout.zip
sha256sum holdout.zip
unzip holdout.zip -d data
cd data
sha256sum -c SHA256SUMS
```

Expect `69465d9f04a88bc4409cd96524b53807149e40dc9f04bb7037128bb9186e8d66`. Extract in a fresh directory to avoid replacing this README. Use the original README inside the archive for the data layout. Do not send labels or density flags to the planner.
