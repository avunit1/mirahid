import usb.core
import usb.backend.libusb1

backend = usb.backend.libusb1.get_backend()
dev = usb.core.find(
    backend=backend,
    idVendor=0x258A,
    idProduct=0x0049
)

print(dev)
