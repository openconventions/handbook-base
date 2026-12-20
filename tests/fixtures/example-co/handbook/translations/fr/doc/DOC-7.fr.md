+++
id = "DOC-7"
revision = 2
title = "Les décisions sont consignées"
short = "Les décisions difficiles à défaire ont une trace qui fait foi, par défaut un fichier chacune dans `{{decisions_dir}}`."
+++

## Rule

Consignez les décisions coûteuses à défaire, ou sur lesquelles d'autres poseront des questions :
contexte, options étudiées, décision et conséquences. Par défaut, écrivez un fichier par décision
dans `{{decisions_dir}}`.

Les décisions peuvent aussi vivre ailleurs, dans un outil de suivi, les procès-verbaux d'une
réunion ou une spécification, à condition que chaque décision ait un seul endroit qui fait foi et
que le README ou `AGENTS.md` dise où elles se trouvent. Quand une décision en change ou en remplace
une autre, consignez-la comme nouvelle entrée et marquez l'ancienne comme remplacée, avec un renvoi
vers la nouvelle, au lieu de la supprimer ou de la réécrire.

## Why

On oublie d'abord les raisons d'une décision. Sans elles, on refait les mêmes discussions ou on
défait des choix dont les raisons tiennent toujours. Un renvoi visible depuis l'ancienne entrée
montre tout de suite si une décision tient encore.
