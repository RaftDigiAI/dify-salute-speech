import os

from dify_plugin import Plugin, DifyPluginEnv

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

# Check CA
ca_path = os.getenv("RUSSIAN_CA_PATH") or "russian_trusted_root_ca_pem.crt"
if not ca_path:
    raise ValueError(
        "RUSSIAN_CA_PATH environment variable not set. Check documentation `How to get Russian CA`"
    )

plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=120))

if __name__ == "__main__":
    plugin.run()
