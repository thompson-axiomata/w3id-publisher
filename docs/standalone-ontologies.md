# Register a standalone ontology with w3id-publisher

Brent Thompson used KWEAVE for automated ontology generation and this kit to prepare independent identifiers. The [photovoltaic optics ontology](https://ucf-photovoltaics.github.io/pv-optics/) is the worked example. See [registration #7615](https://github.com/perma-id/w3id.org/pull/7615) for the submitted files. Its [source repository](https://github.com/ucf-photovoltaics/pv-optics) hosts both human-readable documentation and the Turtle file.

## 1. Check the host first

The publisher creates redirect rules. It does not upload your ontology. Verify that your host serves HTML at the documentation URL and text/turtle at the download URL. Check that the ontology IRI, version IRI, class paths and HTML element IDs agree.

~~~sh
curl -fsSI https://ucf-photovoltaics.github.io/pv-optics/
curl -fsSI https://ucf-photovoltaics.github.io/pv-optics/optics.ttl
~~~

## 2. Generate the registration locally

From the kit root, set PUBLIC_CONTACT to the public maintainer email that should appear in the registration. The following command writes local files only.

~~~sh
python w3id.py new --id pv-optics --title "Photovoltaic optics ontology" \
  --namespace https://w3id.org/pv-optics/ --org "" \
  --ttl https://ucf-photovoltaics.github.io/pv-optics/optics.ttl \
  --docs https://ucf-photovoltaics.github.io/pv-optics/ \
  --maintainer "Brent Thompson" --github TheAlgoDev --email "$PUBLIC_CONTACT"
~~~

Inspect [the example rules](../examples/pv-optics/.htaccess) alongside the generated out/ids/pv-optics/.htaccess. Keep your own contact block. For this release, replace the generated rules from RewriteEngine onward with the example rules. Regenerating overwrites customizations.

The default template expects a single term segment. This release also uses class/ and version/ paths. The custom rules handle Turtle requests first, then send HTML requests for a class to its glossary anchor. The version rule names the exact source run. Preserve an immutable copy of that release before changing the current download target.

## 3. Check and submit one identifier at a time

Copy only the reviewed .htaccess and README.md into ids/pv-optics in a clean perma-id/w3id.org checkout. From that checkout, install the checker dependencies and run the checker.

~~~sh
npm ci --prefix tools/check --ignore-scripts
node tools/check/bin/w3id-check.js ids/pv-optics
~~~

Confirm the checker reports two files. For these examples each registration uses a fresh branch from upstream master and a separate pull request. The kit's generic pr command force-pushes a reusable branch and describes the default media types, so these customized registrations use ordinary Git pushes and individual PR descriptions.

## 4. Verify after the registry merges

~~~sh
python w3id.py check --id pv-optics
curl -sSI -H 'Accept: text/html' https://w3id.org/pv-optics/class/AGeFilm_8663a2bf0b62205a
curl -sSI -H 'Accept: text/turtle' https://w3id.org/pv-optics/class/AGeFilm_8663a2bf0b62205a
~~~

Expect 303 responses. The browser target ends in #AGeFilm_8663a2bf0b62205a and the RDF target ends in optics.ttl. A published website or an open PR alone does not establish that these redirects work.

## Other standalone releases

| Hosted ontology | Registration path | Scope |
|---|---|---|
| [PV reliability](https://ucf-photovoltaics.github.io/pv-reliability/) | /pv-reliability/ · [registration #7613](https://github.com/perma-id/w3id.org/pull/7613) | Module degradation and failure mechanisms |
| [Silicon heterojunction](https://ucf-photovoltaics.github.io/silicon-heterojunction/) | /silicon-heterojunction/ · [registration #7614](https://github.com/perma-id/w3id.org/pull/7614) | Cell materials and interfaces |
| [X-ray computed tomography](https://ucf-photovoltaics.github.io/xray-computed-tomography/) | /xray-computed-tomography/ · [registration #7616](https://github.com/perma-id/w3id.org/pull/7616) | Materials characterization |
| [PV systems](https://ucf-photovoltaics.github.io/pv-systems/) | /pv-systems/ · [registration #7617](https://github.com/perma-id/w3id.org/pull/7617) | Five imports including two hosted supporting modules |
| [Additive manufacturing and materials](https://ucf-photovoltaics.github.io/am-materials/) | /am-materials/ · [registration #7618](https://github.com/perma-id/w3id.org/pull/7618) | Three imports including two hosted supporting modules |
