cmake_minimum_required(VERSION 3.16)
project(haus_c LANGUAGES C)

find_package(CycloneDDS REQUIRED)
# Erzeugt temperatur.c und temperatur.h aus der IDL-Datei
idlc_generate(TARGET temperatur_typ FILES temperatur.idl)

add_executable(sensor sensor.c)
add_executable(anzeige anzeige.c)
target_link_libraries(sensor CycloneDDS::ddsc temperatur_typ)
target_link_libraries(anzeige CycloneDDS::ddsc temperatur_typ)
