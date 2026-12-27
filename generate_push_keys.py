"""Generate local VAPID keys after installing requirements-optional.txt."""
from pathlib import Path
import base64,os
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
p=Path('vapid_private.pem')
if p.exists():raise SystemExit('Key already exists. Refusing to overwrite it.')
key=ec.generate_private_key(ec.SECP256R1())
p.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
try:os.chmod(p,0o600)
except OSError:pass
raw=key.public_key().public_bytes(serialization.Encoding.X962,serialization.PublicFormat.UncompressedPoint)
pub=base64.urlsafe_b64encode(raw).decode().rstrip('=')
print('Add these lines to .env:')
print('VAPID_PRIVATE_KEY=vapid_private.pem')
print('VAPID_PUBLIC_KEY='+pub)
print('VAPID_SUBJECT=mailto:your-email@example.com')
print('Keep the private key file secret.')
