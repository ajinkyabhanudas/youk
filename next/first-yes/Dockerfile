FROM python:3.12-slim
COPY MAKE.md CHANGE.md /srv/
COPY app /srv/app
RUN useradd -m fy && mkdir /data && chown fy /data
USER fy
WORKDIR /srv/app
ENV HOST=0.0.0.0 PORT=8090 FY_DB=/data/first-yes.db FY_HTTPS=1
VOLUME /data
EXPOSE 8090
CMD ["python3", "server.py"]
