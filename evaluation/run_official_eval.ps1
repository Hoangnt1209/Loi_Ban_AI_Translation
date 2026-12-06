param(
    [Parameter(Mandatory=$true)][string]$Tag,
    [Parameter(Mandatory=$true)][string]$Gguf
)
$ErrorActionPreference = "Stop"
Write-Host "=================================================================="
Write-Host "OFFICIAL FULL 8-SUITE (748 CASES) EVAL: $Tag ($Gguf)"
Write-Host "=================================================================="
python -X utf8 -u evaluation\eval_police_field_24.py --prompt-style hy_mt --gguf $Gguf --output "evaluation\daily_qa_round\${Tag}_police24.json"
python -X utf8 -u evaluation\field_propaganda_stress_40.py --gguf $Gguf --out "evaluation\daily_qa_round\field40_${Tag}.json"
python -X utf8 -u evaluation\redteam_stress_80.py --gguf $Gguf --out "evaluation\daily_qa_round\redteam_stress_80_${Tag}.json"
python -X utf8 -u evaluation\run_user_live_stress_30.py --gguf $Gguf --out "evaluation\daily_qa_round\user_live_stress_30_${Tag}.json"
python -X utf8 -u evaluation\hackathon_judge_stress_50.py --gguf $Gguf --out "evaluation\daily_qa_round\hackathon_judge_50_${Tag}.json"
python -X utf8 -u evaluation\eval_v21_blind_100.py --gguf $Gguf --out "evaluation\daily_qa_round\blind100_${Tag}.json"
python -X utf8 -u evaluation\eval_v23_multiturn_100.py --gguf $Gguf --out "evaluation\daily_qa_round\multiturn100_${Tag}.json"
python -X utf8 -u evaluation\eval_v4_raw_q8.py --prompt-style hy_mt --gguf "${Tag}=${Gguf}" --output "evaluation\daily_qa_round\${Tag}_raw.json"
Write-Host "=== SCOREBOARD ==="
python -X utf8 evaluation\score_8suites.py $Tag
