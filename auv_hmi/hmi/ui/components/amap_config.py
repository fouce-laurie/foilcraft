"""按来源成组读取高德配置，兼容早于用户变量启动的 Windows 终端。"""

from dataclasses import dataclass
import os
import sys


MAP_VARIABLES = (
    "AUV_HMI_AMAP_KEY",
    "AUV_HMI_AMAP_SECURITY_CODE",
    "AUV_HMI_AMAP_SERVICE_HOST",
    "AUV_HMI_AMAP_ORIGIN",
)


@dataclass(frozen=True, repr=False)
class MapConfig:
    key: str
    security_code: str
    service_host: str
    origin: str

    @classmethod
    def from_environment(cls, values):
        return cls(*(values.get(name, "").strip() for name in MAP_VARIABLES))

    @property
    def missing(self):
        fields = []
        if not self.key:
            fields.append("Key")
        if not (self.security_code or self.service_host):
            fields.append("安全密钥（或安全代理）")
        return "和".join(fields)


def _windows_user_environment():
    values = {}
    if sys.platform == "win32":
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", access=winreg.KEY_QUERY_VALUE) as key:
                for name in MAP_VARIABLES:
                    try:
                        value, kind = winreg.QueryValueEx(key, name)
                    except FileNotFoundError:
                        continue
                    if kind == winreg.REG_EXPAND_SZ:
                        value = winreg.ExpandEnvironmentStrings(value)
                    if isinstance(value, str):
                        values[name] = value
        except OSError:
            # 当前账户可能没有用户变量或无权读取注册表。仍可使用进程配置和离线图。
            pass
    return values


def read_map_config():
    process = MapConfig.from_environment(os.environ)
    if not process.missing:
        return process
    account = MapConfig.from_environment(_windows_user_environment())
    # 始终从同一来源取 Key、鉴权方式和来源域名，避免旧 Key 配上另一套密钥或代理。
    if account.key or account.security_code or account.service_host:
        return account
    return process
