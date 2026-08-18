cd ~/lead_radar
zip -r ../lead_radar_v1.zip \
    app.py config.py database.py requirements.txt \
    run_discovery.py run_collection.py run_videos.py \
    write_corporate_css.py SHARE_README.md \
    discovery/ collection/ templates/ \
    --exclude "*.pyc" --exclude "__pycache__/*" \
    --exclude "*.log" --exclude "*.db"
echo "Done"
ls -lh ~/lead_radar_v1.zip
