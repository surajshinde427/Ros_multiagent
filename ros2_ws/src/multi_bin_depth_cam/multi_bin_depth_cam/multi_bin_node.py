import rclpy, numpy as np, cv2, yaml
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge

def polygon_mask(shape_hw, pts_xy):
    h, w = shape_hw
    m = np.zeros((h, w), dtype=np.uint8)
    import numpy as _np
    import cv2 as _cv2
    _cv2.fillPoly(m, [_np.array(pts_xy, dtype=_np.int32)], 1)
    return m.astype(bool)

class MultiBinDepthNode(Node):
    def __init__(self):
        super().__init__('multi_bin_depth')
        self.declare_parameter('config_path', '')
        cfg_path = self.get_parameter('config_path').get_parameter_value().string_value
        with open(cfg_path, 'r') as f:
            data = yaml.safe_load(f)
        self.bins = data['bins']

        self.bridge = CvBridge()
        self.sub = self.create_subscription(Image, '/camera/depth/image_raw', self.on_depth, 10)

        self.pubs = {b['id']: self.create_publisher(Float32, f"/bins/{b['id']}/fill_pct", 10)
                     for b in self.bins}

        self.last_shape = None
        self.masks = None
        self.get_logger().info(f"Loaded {len(self.bins)} bins from {cfg_path}")

        # Global defaults; prefer per-bin values from YAML after calibration
        self.d_empty_default = 2.20   # median depth when empty
        self.d_rim_default   = 2.00   # median depth when at rim level

    def setup_masks(self, shape):
        self.last_shape = shape
        self.masks = [polygon_mask(shape, b['roi_pixels']) for b in self.bins]

    def on_depth(self, msg: Image):
        depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='32FC1')  # meters
        if self.masks is None or self.last_shape != depth.shape:
            self.setup_masks(depth.shape)

        for b, mask in zip(self.bins, self.masks):
            vals = depth[mask]
            vals = vals[np.isfinite(vals)]
            vals = vals[(vals > 0.05) & (vals < 50.0)]
            if vals.size < 200:
                # Could publish NaN or skip; here we skip to avoid stale data
                continue
            d_med = float(np.median(vals))

            # Use per-bin calibration if present
            d_empty = float(b.get('d_empty', self.d_empty_default))
            d_rim   = float(b.get('d_rim',   self.d_rim_default))
            eps = max(1e-6, (d_empty - d_rim))

            # Normalize: closer depth (smaller d) means fuller bin
            fill = float(np.clip((d_empty - d_med) / eps, 0.0, 1.0))
            self.pubs[b['id']].publish(Float32(data=fill))

def main():
    rclpy.init()
    rclpy.spin(MultiBinDepthNode())
    rclpy.shutdown()

if __name__ == '__main__':
    main()
