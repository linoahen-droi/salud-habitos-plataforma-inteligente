"""Pruebas del modelo de dominio orientado a objetos."""

from src.modelos.persona import Persona, PortafolioPersonas, RegistroDiario


def crear_persona(**kwargs) -> Persona:
    parametros = dict(
        id_persona=1, nombre="Ana", edad=25, sexo="Femenino", ocupacion="Estudiante",
        altura=1.65, peso=60.0,
        registro=RegistroDiario(horas_sueno=8, comidas_saludables=3, minutos_actividad=45,
                                litros_agua=2.5, nivel_estres=2, horas_pantalla=4),
    )
    parametros.update(kwargs)
    return Persona(**parametros)


def test_calculos_basicos_y_saneamiento() -> None:
    persona = crear_persona()
    assert round(persona.imc, 2) == round(60 / 1.65 ** 2, 2)
    assert persona.categoria_imc == "Normal"
    assert persona.puntaje_habitos() >= 85.0
    assert persona.porcentaje_meta("sueno") == 100.0


def test_caso_borde_valores_negativos_y_cero() -> None:
    persona = crear_persona(
        edad=-5, altura=-1, peso=-20,
        registro=RegistroDiario(horas_sueno=-3, litros_agua=-1, nivel_estres=0),
    )
    assert persona.edad == 1
    assert persona.altura == 0.5
    assert persona.peso == 20.0
    assert persona.registro.horas_sueno == 0.0
    assert persona.registro.nivel_estres == 1.0


def test_habitos_donde_menos_es_mejor() -> None:
    persona = crear_persona(registro=RegistroDiario(nivel_estres=1.5, horas_pantalla=3))
    assert persona.porcentaje_meta("estres") == 100.0
    assert persona.porcentaje_meta("pantallas") == 100.0
    persona2 = crear_persona(registro=RegistroDiario(nivel_estres=5, horas_pantalla=10))
    assert persona2.porcentaje_meta("estres") < 100.0
    assert persona2.porcentaje_meta("pantallas") < 100.0


def test_portafolio_busqueda() -> None:
    portafolio = PortafolioPersonas([crear_persona(id_persona=1), crear_persona(id_persona=2)])
    portafolio.agregar(crear_persona(id_persona=3))
    assert portafolio.total() == 3
    assert portafolio.buscar_por_id(2).id_persona == 2
    assert portafolio.buscar_por_id(99) is None
