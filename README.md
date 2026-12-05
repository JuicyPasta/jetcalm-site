# jetcalm-site

What serves [jetcalm.app](https://jetcalm.app/): the free [turbulence forecast](https://jetcalm.app/turbulence-forecast/), map, tracker and articles of [Jetcalm](https://jetcalm.app/).

There is no site in here. The pages are written and built in [juicypasta.github.io](https://github.com/JuicyPasta/juicypasta.github.io) under `jetcalm/`, and `mirror.py` copies them to the root of jetcalm.app every hour. To change a page, change it there, then run the mirror if it can't wait:

```sh
gh workflow run mirror.yml -R JuicyPasta/jetcalm-site
```

jetcalm.app is the pages' one address. At the old one (`juicypasta.github.io/jetcalm/`) every tool and article page sends visitors to the same page here, query and `#` kept, so a forecast shared from an old build of the app still opens: a meta refresh and a script in a marked block of its `<head>` (`<!-- old-host-redirect -->`), which the mirror takes out. A page or script that would still redirect here stops the run and nothing is published, because it would send the page to itself forever. The home page, support and privacy keep answering at the old host, where the apps and the store listings link them, and the privacy policy is the one page whose canonical address stays there.

The forecast data is in [jetcalm-data](https://github.com/JuicyPasta/jetcalm-data) and is read from `juicypasta.github.io/jetcalm-data/` by the pages and the apps. It does not move.

```sh
python mirror.py ../juicypasta.github.io out    # the site, as it would be published
python -m pytest -q test_mirror.py
```
