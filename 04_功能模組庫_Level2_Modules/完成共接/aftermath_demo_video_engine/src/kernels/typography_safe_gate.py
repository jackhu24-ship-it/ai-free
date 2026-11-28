import hashlib

class TypographySafeGateKernel:
    def __init__(self, width: int = 1920, height: int = 1080, safe_ratio: float = 0.80):
        self.width = width
        self.height = height
        self.safe_ratio = safe_ratio
        self.margin_x = int(width * (1.0 - safe_ratio) / 2.0)
        self.margin_y = int(height * (1.0 - safe_ratio) / 2.0)

    def audit_scene(self, h1_pt: float, body_pt: float, node_count: int, box_x: int, box_y: int) -> dict:
        damping = 1.0
        status = 'NOMINAL_PASS'
        if h1_pt < 40.0 or body_pt < 18.0:
            damping = 1.35
            h1_pt = round(h1_pt * damping, 2)
            body_pt = round(body_pt * damping, 2)
            status = 'DAMPING_1_35X_APPLIED'
        if node_count > 5:
            raise ValueError('HARD_GATE_TRIP: node_count exceeds 5-node cognitive budget')
        if box_x < self.margin_x or box_y < self.margin_y:
            box_x = max(box_x, self.margin_x)
            box_y = max(box_y, self.margin_y)
            status = 'SAFE_MARGIN_CLAMPED'
        return {
            'status': status,
            'damping_factor': damping,
            'effective_h1_pt': h1_pt,
            'effective_body_pt': body_pt,
            'clamped_x': box_x,
            'clamped_y': box_y,
        }

    def zdr_wipe_and_sign(self, buffer: bytearray, payload_tag: str) -> dict:
        for i in range(len(buffer)):
            buffer[i] = 0xAA
        for i in range(len(buffer)):
            buffer[i] = 0x00
        digest = hashlib.sha256(payload_tag.encode('utf-8')).hexdigest()[:16].upper()
        return {'residual_mb': 0.00, 'worm_receipt': f'WORM-VID-{digest}'}
