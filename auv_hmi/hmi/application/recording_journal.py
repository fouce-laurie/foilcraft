"""在后台把本次数据记录逐行写入 UTF-8 文本。"""

import json
from queue import SimpleQueue
from threading import Thread


class RecordingJournal:
    def __init__(self, folder, completed):
        self.folder = folder
        self.queue = SimpleQueue()
        self.completed = completed
        Thread(target=self._write, name="communication-journal", daemon=True).start()

    def append(self, event):
        self.queue.put(event)

    def finish(self):
        self.queue.put(None)

    def _write(self):
        columns = ("时间", "方向", "链路", "来源", "类型")
        drained = False
        try:
            with (self.folder / "通信记录.txt").open("w", encoding="utf-8", buffering=1) as stream:
                stream.write("\t".join((*columns, "内容")) + "\n")
                for event in iter(self.queue.get, None):
                    fields = [event[key] for key in columns]
                    # JSON 转义参数内的换行和制表符，一次操作或收发始终占一行。
                    fields.append(json.dumps(event["内容"], ensure_ascii=False, default=str))
                    stream.write("\t".join(fields) + "\n")
                drained = True
        except Exception as error:
            if not drained:
                # 目录或磁盘出错时仍等到停止记录，归档不能抢在录屏结束前。
                for _ in iter(self.queue.get, None):
                    pass
            self.completed(f"通信记录保存失败：{error}")
        else:
            self.completed("")
