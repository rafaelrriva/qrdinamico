"""Consulta o GA4 e grava stats.json com as leituras (evento qr_scan) de cada QR code.

Variáveis de ambiente (Secrets do repositório):
  GA_PROPERTY_ID   ID numérico da propriedade GA4 (ex.: 123456789)
  GA_CREDENTIALS   JSON da conta de serviço com acesso de Leitor na propriedade

Requer a dimensão personalizada de evento `qr_code` registrada no GA4.
"""
import json
import os
from collections import defaultdict
from datetime import datetime, timezone

from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange, Dimension, Filter, FilterExpression, Metric, RunReportRequest,
)
from google.oauth2 import service_account

PROPERTY = os.environ["GA_PROPERTY_ID"].strip()
creds = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GA_CREDENTIALS"]),
    scopes=["https://www.googleapis.com/auth/analytics.readonly"],
)
client = BetaAnalyticsDataClient(credentials=creds)

ONLY_SCANS = FilterExpression(filter=Filter(
    field_name="eventName",
    string_filter=Filter.StringFilter(value="qr_scan"),
))
ALL_TIME = DateRange(start_date="2020-01-01", end_date="today")


def report(dimensions, date_range=ALL_TIME):
    req = RunReportRequest(
        property=f"properties/{PROPERTY}",
        dimensions=[Dimension(name=d) for d in dimensions],
        metrics=[Metric(name="eventCount")],
        date_ranges=[date_range],
        dimension_filter=ONLY_SCANS,
        limit=100000,
    )
    for row in client.run_report(req).rows:
        yield [v.value for v in row.dimension_values], int(row.metric_values[0].value)


stats = defaultdict(lambda: {"total": 0, "ult7": 0, "ultima": "", "dispositivos": {}})

# Total e última data com leitura
for (code, date), n in report(["customEvent:qr_code", "date"]):
    if not code or code == "(not set)":
        continue
    s = stats[code]
    s["total"] += n
    d = f"{date[:4]}-{date[4:6]}-{date[6:]}"
    if d > s["ultima"]:
        s["ultima"] = d

# Últimos 7 dias
for (code,), n in report(["customEvent:qr_code"], DateRange(start_date="7daysAgo", end_date="today")):
    if code in stats:
        stats[code]["ult7"] = n

# Dispositivos (mobile / desktop / tablet)
for (code, device), n in report(["customEvent:qr_code", "deviceCategory"]):
    if code in stats:
        stats[code]["dispositivos"][device] = n

out = {
    "atualizado": datetime.now(timezone.utc).isoformat(timespec="minutes"),
    "qrs": dict(sorted(stats.items())),
}
with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"{len(stats)} QR codes com leituras")
