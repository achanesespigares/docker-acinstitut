FROM gcc:16 AS taller
WORKDIR /taller
COPY media.c .
RUN gcc -O2 -static media.c -o media

FROM scratch
COPY --from=taller /taller/media /media
CMD ["/media"]
