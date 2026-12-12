FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 poppler-utils libseccomp2 \
    && apt-get clean
WORKDIR /opt/fieldbook
COPY knowledge/ ./knowledge/
USER 65532:65532
ENTRYPOINT ["/usr/bin/python3", "-IB", "/opt/fieldbook/knowledge/docker_entry.py"]
