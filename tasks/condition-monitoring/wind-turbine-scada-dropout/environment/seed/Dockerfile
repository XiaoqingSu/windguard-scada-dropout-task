FROM assetopsbench/runtime:base
RUN mkdir /srv/seed
COPY generate.py provision.py /srv/seed/
COPY data /srv/seed/data
RUN chmod 755 /srv/seed /srv/seed/data \
    && chmod 444 /srv/seed/generate.py /srv/seed/provision.py /srv/seed/data/*
ENV PYTHONPATH=/srv/src:/srv/seed
CMD ["python", "/srv/seed/provision.py"]
