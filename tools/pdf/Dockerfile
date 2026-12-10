# Build environment for build_pdfs.py. Nothing here is installed on the host.
FROM python:3.12-slim-bookworm

RUN apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends \
      libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
      weasyprint==70.0 pydyf==0.13.0 pikepdf==10.18.4 \
      pillow==13.0.0 fonttools==4.69.1 brotli==1.2.1

# The site's two typefaces, as static files. Both are under the SIL Open Font License.
ADD https://registry.npmjs.org/@fontsource/lato/-/lato-5.3.1.tgz /tmp/lato.tgz
ADD https://registry.npmjs.org/@fontsource/merriweather/-/merriweather-5.3.1.tgz /tmp/merriweather.tgz
RUN mkdir -p /fonts \
 && for f in lato merriweather; do \
      tar -xzf /tmp/$f.tgz -C /fonts --strip-components=2 --wildcards "package/files/$f-latin-[47]00-*.woff2"; \
    done \
 && rm /tmp/*.tgz && ls /fonts
