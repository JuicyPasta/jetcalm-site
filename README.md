# jetcalm-site

What serves [jetcalm.app](https://jetcalm.app/): the free [turbulence forecast](https://jetcalm.app/turbulence-forecast/), map, tracker and articles of [Jetcalm](https://jetcalm.app/).

There is no site in here. The pages are written and built in [juicypasta.github.io](https://github.com/JuicyPasta/juicypasta.github.io) under `jetcalm/`, and `mirror.py` copies them to the root of jetcalm.app every hour. To change a page, change it there, then run the mirror if it can't wait:

```sh
gh workflow run mirror.yml -R JuicyPasta/jetcalm-site
```

Both hosts serve the same files. jetcalm.app is the pages' canonical address; the old one (`juicypasta.github.io/jetcalm/`) keeps working because the apps and the store listings link to it. The privacy policy is the one page whose canonical address stays at the old host.

The forecast data is in [jetcalm-data](https://github.com/JuicyPasta/jetcalm-data) and is read from `juicypasta.github.io/jetcalm-data/` by the pages and the apps. It does not move.

```sh
python mirror.py ../juicypasta.github.io out    # the site, as it would be published
python -m pytest -q test_mirror.py
```
