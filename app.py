from flask import Flask, render_template, jsonify, request
import requests

app = Flask(__name__)

API_KEY = "ABZc6bcb3ac20"
AFF_ID = "473"
BASE_URL = "https://digitizemedia.jump2cloud.org"


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/report')
def report():

    from_date = request.args.get("from", "2026-04-01")
    to_date = request.args.get("to", "2026-04-30")

    url = f"{BASE_URL}/affiliateapi/affiliate/report/affiliate_id/{AFF_ID}/key/{API_KEY}/offer_id/optional/report_type/performance/aff_sub/optional/aff_sub2/optional/aff_sub3/optional/aff_sub4/optional/aff_sub5/optional/from/{from_date}/to/{to_date}/country/optional"

    res = requests.get(url)
    raw = res.text

    lines = raw.split("\n")

    data = []
    current = {}

    for line in lines:
        line = line.strip()

        if "[offer_name]" in line:
            current["offer"] = line.split("=>")[-1].strip()

        elif "[aff_sub2]" in line:
            current["sub_id"] = line.split("=>")[-1].strip()

        elif "[clicks]" in line:
            current["clicks"] = int(line.split("=>")[-1].strip() or 0)

        elif "[conversion]" in line:
            current["conversion"] = int(line.split("=>")[-1].strip() or 0)

        elif "[payout]" in line:
            current["payout"] = float(line.split("=>")[-1].strip() or 0)

        elif "[created_at]" in line:
            current["date"] = line.split("=>")[-1].strip()

        if "[cpc]" in line:
            data.append(current)
            current = {}

    # 🔥 GROUP BY SUB AFFILIATE
    grouped = {}

    for item in data:
        sub = item.get("sub_id") or "Unknown"

        if sub not in grouped:
            grouped[sub] = {
                "sub_id": sub,
                "clicks": 0,
                "conversion": 0,
                "payout": 0,
                "date": item.get("date", "-")
            }

        grouped[sub]["clicks"] += item.get("clicks", 0)
        grouped[sub]["conversion"] += item.get("conversion", 0)
        grouped[sub]["payout"] += item.get("payout", 0)

    result = list(grouped.values())

    return jsonify({"data": result})


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=10000)