#!/usr/bin/env python3
"""腾讯云轻量服务器 API - 防火墙规则管理"""
import hashlib, hmac, json, os, time, datetime
from urllib import request, error

SECRET_ID = os.environ.get("TENCENT_SECRET_ID", "YOUR_SECRET_ID")
SECRET_KEY = os.environ.get("TENCENT_SECRET_KEY", "YOUR_SECRET_KEY")

def call_api(action, params, region, service="lighthouse", version="2020-03-24"):
    timestamp = int(time.time())
    date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    
    payload = json.dumps(params)
    host = f"{service}.tencentcloudapi.com"
    
    http_request_method = "POST"
    canonical_uri = "/"
    canonical_querystring = ""
    ct = "application/json; charset=utf-8"
    
    canonical_headers = f"content-type:{ct}\nhost:{host}\nx-tc-action:{action.lower()}\n"
    signed_headers = "content-type;host;x-tc-action"
    hashed_request_payload = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    
    canonical_request = (f"{http_request_method}\n"
                        f"{canonical_uri}\n"
                        f"{canonical_querystring}\n"
                        f"{canonical_headers}\n"
                        f"{signed_headers}\n"
                        f"{hashed_request_payload}")
    
    credential_scope = f"{date}/{service}/tc3_request"
    string_to_sign = (f"TC3-HMAC-SHA256\n{timestamp}\n{credential_scope}\n"
                      f"{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}")
    
    def sign(key, msg):
        return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()
    
    secret_date = sign(("TC3" + SECRET_KEY).encode("utf-8"), date)
    secret_service = sign(secret_date, service)
    secret_signing = sign(secret_service, "tc3_request")
    signature = hmac.new(secret_signing, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()
    
    authorization = (f"TC3-HMAC-SHA256 Credential={SECRET_ID}/{credential_scope}, "
                     f"SignedHeaders={signed_headers}, Signature={signature}")
    
    headers = {
        "Authorization": authorization,
        "Content-Type": ct,
        "Host": host,
        "X-TC-Action": action,
        "X-TC-Timestamp": str(timestamp),
        "X-TC-Version": version,
        "X-TC-Region": region,
    }
    
    req = request.Request(f"https://{host}", data=payload.encode("utf-8"), headers=headers)
    try:
        with request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as e:
        return json.loads(e.read().decode("utf-8"))

# 遍历所有区域找实例
regions = ["ap-beijing", "ap-shanghai", "ap-guangzhou", "ap-nanjing", "ap-chengdu",
           "ap-hongkong", "ap-singapore", "na-siliconvalley", "eu-frankfurt"]

instance_id = None
found_region = None

for region in regions:
    print(f"\n查询区域: {region}")
    resp = call_api("DescribeInstances", {"Limit": 20}, region=region)
    total = resp.get("Response", {}).get("TotalCount", 0)
    print(f"  实例数: {total}")
    
    if total > 0:
        for inst in resp["Response"]["InstanceSet"]:
            pub_ip = inst.get("PublicAddresses", [None])[0]
            print(f"  实例: {inst['InstanceId']} IP: {pub_ip}")
            if pub_ip == "49.234.30.133":
                instance_id = inst["InstanceId"]
                found_region = region
                print(f"  >>> 找到目标实例!")
                break
        if instance_id:
            break

if not instance_id:
    print("\n未找到实例! 请检查IP是否正确")
    exit(1)

print(f"\n实例ID: {instance_id}, 区域: {found_region}")

# 查防火墙规则
print("\n查询防火墙规则...")
fw_resp = call_api("DescribeFirewallRules", {"InstanceId": instance_id}, region=found_region)
print(json.dumps(fw_resp, indent=2, ensure_ascii=False))

# 添加规则
print("\n添加3000和222端口规则...")
create_resp = call_api("CreateFirewallRules", {
    "InstanceId": instance_id,
    "FirewallRules": [
        {
            "Protocol": "TCP",
            "Port": "3000",
            "CidrBlock": "0.0.0.0/0",
            "Action": "ACCEPT",
            "FirewallRuleDescription": "Gitea Web"
        },
        {
            "Protocol": "TCP",
            "Port": "222",
            "CidrBlock": "0.0.0.0/0",
            "Action": "ACCEPT",
            "FirewallRuleDescription": "Gitea SSH"
        }
    ]
}, region=found_region)
print(json.dumps(create_resp, indent=2, ensure_ascii=False))

# 验证
print("\n再次查询防火墙规则...")
fw_resp2 = call_api("DescribeFirewallRules", {"InstanceId": instance_id}, region=found_region)
print(json.dumps(fw_resp2, indent=2, ensure_ascii=False))
