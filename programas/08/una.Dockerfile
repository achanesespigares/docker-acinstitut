FROM gcc:16
WORKDIR /taller
COPY media.c .
RUN gcc -O2 -static media.c -o media
CMD ["./media"]
