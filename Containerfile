FROM docker.io/library/python:3.13-slim-trixie@sha256:493c6c74ffc9a9c235ac232846b1fef2820e08dcdf3ac3218b31a9ca074ff66d
WORKDIR /opt/prod/bmgeoip
COPY deploy/container/requirements.txt /tmp/requirements.txt
RUN python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r /tmp/requirements.txt && python -m pip check
COPY bmgeoip/ bmgeoip/
COPY bmgeoip-server.py ./
COPY pages/images/bmgeoip.png pages/images/
USER 65532:65532
EXPOSE 54300 54301
ENTRYPOINT ["python","-B","-u","bmgeoip-server.py","--lookup-only","--database-env","/run/bmgeoip/database.env"]
