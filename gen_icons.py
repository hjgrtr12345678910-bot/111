"""Generate simple PNG icons for PWA – no dependencies."""
import struct
import zlib

def create_png(width, height, r, g, b, a=255):
    """Create a minimal PNG. Returns bytes."""
    # PNG signature
    sig = b'\x89PNG\r\n\x1a\n'

    # IHDR
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)  # 8bit RGBA
    ihdr = make_chunk(b'IHDR', ihdr_data)

    # Raw image data: filter byte + RGBA per pixel per row
    raw = b''
    cx, cy = width // 2, height // 2
    radius = int(min(width, height) * 0.35)

    for y in range(height):
        raw += b'\x00'  # filter: none
        for x in range(width):
            # Draw a circle
            dx, dy = x - cx, y - cy
            dist = (dx * dx + dy * dy) ** 0.5

            if dist <= radius:
                # Draw play triangle inside circle
                tx = x - cx + int(radius * 0.15)
                ty = y - cy
                tri_h = int(radius * 0.7)
                tri_w = int(radius * 0.6)
                # Triangle: centered pointing right
                left = -tri_w // 3
                right = left + tri_w
                top = -tri_h // 2
                bottom = tri_h // 2

                # Barycentric test for triangle
                in_tri = False
                if left <= tx <= right and top <= ty <= bottom:
                    # Point-in-triangle via half-planes
                    def side(ax, ay, bx, by, px, py):
                        return (bx - ax) * (py - ay) - (by - ay) * (px - ax)

                    s1 = side(left, top, right, 0, tx, ty)
                    s2 = side(right, 0, left, bottom, tx, ty)
                    s3 = side(left, bottom, left, top, tx, ty)
                    in_tri = (s1 >= 0 and s2 >= 0 and s3 >= 0) or (s1 <= 0 and s2 <= 0 and s3 <= 0)

                if in_tri:
                    raw += struct.pack('BBBB', 255, 255, 255, 255)  # white triangle
                else:
                    raw += struct.pack('BBBB', r, g, b, a)
            else:
                raw += struct.pack('BBBB', 0, 0, 0, 0)  # transparent

    # IDAT
    idat_data = zlib.compress(raw)
    idat = make_chunk(b'IDAT', idat_data)

    # IEND
    iend = make_chunk(b'IEND', b'')

    return sig + ihdr + idat + iend

def make_chunk(chunk_type, data):
    chunk = chunk_type + data
    crc = struct.pack('>I', zlib.crc32(chunk) & 0xFFFFFFFF)
    return struct.pack('>I', len(data)) + chunk + crc

# Generate icons
for size in [192, 512]:
    png = create_png(size, size, 59, 130, 246)  # #3b82f6 blue
    with open(f'icon-{size}.png', 'wb') as f:
        f.write(png)
    print(f'Created icon-{size}.png ({len(png)} bytes)')

print('Done.')
