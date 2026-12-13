set -e
unset PYTHONPATH FALLS_DATA FALLS_WORKERS FALLS_OUT RESULT_ROOT
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
date -u
sha256sum ../Falls-Complete.zip
unzip -q ../Falls-Complete.zip
python3.12 -m venv env
source env/bin/activate
cd Recurrent-Falls
python --version
node -v
python -m pip install --disable-pip-version-check -r requirements.txt > ../pip.log 2>&1
python -m pip check
python -m pip freeze > ../freeze.txt
python verify.py > ../before.log 2>&1
date -u
time python run.py full > ../execution.log 2>&1
echo "full exit 0"
date -u
python tests/compare_run.py > ../compare.log 2>&1
python verify.py > ../after.log 2>&1
echo PASS
date -u
