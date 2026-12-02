"""Preview and explicitly approve a privacy-safe local CFO profile."""
import argparse, json, os, sys, tempfile
from pathlib import Path

FORBIDDEN={"password","credential","otp","cvv","pin","account_number","card_number","upi_id"}

def validate(value, path="profile"):
    if isinstance(value, dict):
        for key, child in value.items():
            normal=str(key).lower().replace("-","_")
            if normal in FORBIDDEN or any(token in normal for token in ("password","credential","account_number","card_number")):
                raise ValueError(f"sensitive field is not allowed: {path}.{key}")
            validate(child,f"{path}.{key}")
    elif isinstance(value,list):
        for index,child in enumerate(value): validate(child,f"{path}[{index}]")
    elif isinstance(value,float):
        raise ValueError(f"{path} must use quoted decimal strings, not JSON floats")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("proposed",help="proposed JSON profile")
    p.add_argument("--profile",default="finance-profile.json",help="local profile destination")
    p.add_argument("--approve",action="store_true",help="explicitly approve writing the preview")
    a=p.parse_args()
    try:
        proposal=json.loads(Path(a.proposed).read_text(encoding="utf-8"))
        if not isinstance(proposal,dict): raise ValueError("profile root must be an object")
        validate(proposal)
        preview=json.dumps(proposal,indent=2,sort_keys=True)
        if not a.approve:
            print(json.dumps({"status":"preview_only","profile":proposal},indent=2,sort_keys=True))
            return 0
        destination=Path(a.profile).expanduser()
        destination.parent.mkdir(parents=True,exist_ok=True)
        if destination.exists():
            backup=destination.with_suffix(destination.suffix+".bak")
            backup.write_bytes(destination.read_bytes())
        fd,temp=tempfile.mkstemp(prefix=destination.name+".",dir=destination.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as handle:
                handle.write(preview+"\n"); handle.flush(); os.fsync(handle.fileno())
            os.replace(temp,destination)
        finally:
            if os.path.exists(temp): os.unlink(temp)
        print(json.dumps({"status":"saved","profile_path":str(destination)},indent=2))
        return 0
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print(f"error: {exc}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
