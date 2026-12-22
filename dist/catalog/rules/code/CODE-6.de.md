+++
id = "CODE-6"
revision = 1
title = "Generierte Dateien sind gekennzeichnet und aktuell"
short = "Generierte Dateien sind gekennzeichnet, nie von Hand bearbeitet, und die Prüfungen erkennen veraltete Stände."
+++

## Rule

Mach generierte Dateien erkennbar, durch eine Kopfzeile, einen eigenen Ordner oder eine
Kennzeichnung, die die Plattform versteht. Bearbeite sie nie von Hand; erneuere sie nur über ihren
Generator. Nenne den Generator und seine Quelle, und lass die Prüfungen des Repositorys erkennen,
wenn eine committete Datei nicht mehr zu ihrer Quelle passt.

## Why

Sonst überschreibt der nächste Lauf des Generators eine Handänderung, und niemand merkt es; und
eine veraltete Datei fällt erst auf, wenn etwas, das darauf aufbaut, in Produktion bricht.

## Example

Ein Client, der aus einem API-Vertrag generiert ist, beginnt mit der Zeile
`// Code generated … DO NOT EDIT.`, und das Prüftor generiert ihn neu und schlägt bei einem
Unterschied fehl. Ein Inhaltsverzeichnis in der Dokumentation baut ein Skript neu, das die Prüfungen
aufrufen.
