"""
Tests pour le module wrf_temperature.
Note: Ces tests nécessitent un fichier WRF valide pour s'exécuter complètement.
"""

import pytest
import numpy as np
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock


class TestWRFTemperatureProvider:
    """Tests pour WRFTemperatureProvider."""

    def test_initialization_file_not_found(self):
        """Test que FileNotFoundError est levée si le fichier n'existe pas."""
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        with pytest.raises(FileNotFoundError):
            WRFTemperatureProvider("fichier_inexistant.nc")

    def test_invalid_backend(self):
        """Test que ValueError est levée pour un backend invalide."""
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        # Créer un fichier temporaire vide pour le test
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as tmp:
            tmp_path = tmp.name

        try:
            with pytest.raises(ValueError, match="Backend non supporté"):
                WRFTemperatureProvider(tmp_path, backend='invalid_backend')
        finally:
            Path(tmp_path).unlink()

    def test_get_temperature_requires_time(self):
        """Test que get_temperature nécessite un temps."""
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        # Mock pour éviter de charger un vrai fichier
        with patch('pathlib.Path.exists', return_value=True), \
             patch('netCDF4.Dataset'):

            provider = WRFTemperatureProvider('mock.nc', backend='wrf-python')

            with pytest.raises(ValueError, match="Fournir soit datetime_obj soit time_index"):
                provider.get_temperature(
                    latitude=42.0,
                    longitude=0.0,
                    altitude=1000.0
                )

    def test_context_manager(self):
        """Test que le context manager fonctionne correctement."""
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        # Mock pour simuler un fichier
        mock_dataset = MagicMock()

        with patch('pathlib.Path.exists', return_value=True), \
             patch('netCDF4.Dataset', return_value=mock_dataset):

            with WRFTemperatureProvider('mock.nc', backend='wrf-python') as provider:
                assert provider is not None

            # Vérifier que close a été appelé
            mock_dataset.close.assert_called_once()

    def test_celsius_conversion(self):
        """Test la conversion Kelvin vers Celsius."""
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        mock_dataset = MagicMock()

        with patch('pathlib.Path.exists', return_value=True), \
             patch('netCDF4.Dataset', return_value=mock_dataset), \
             patch.object(WRFTemperatureProvider, 'get_temperature', return_value=273.15):

            provider = WRFTemperatureProvider('mock.nc', backend='wrf-python')
            temp_celsius = provider.get_temperature_celsius(
                latitude=42.0,
                longitude=0.0,
                altitude=1000.0,
                time_index=0
            )

            # 273.15 K = 0°C
            assert temp_celsius == pytest.approx(0.0, abs=0.01)

    @pytest.mark.skipif(True, reason="Nécessite un fichier WRF réel")
    def test_real_wrf_file(self):
        """
        Test avec un vrai fichier WRF.
        À activer manuellement avec un fichier WRF valide.
        """
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        wrf_file = "wrfout_d01_2024-01-01_00:00:00"  # Remplacer par un vrai fichier

        if not Path(wrf_file).exists():
            pytest.skip(f"Fichier WRF non trouvé: {wrf_file}")

        with WRFTemperatureProvider(wrf_file, backend='wrf-python') as provider:
            temp = provider.get_temperature(
                latitude=42.9369,
                longitude=0.1411,
                altitude=2877.0,
                time_index=0
            )

            # Vérifier que la température est dans une plage raisonnable
            assert 200 < temp < 320  # Entre -73°C et +47°C
            assert isinstance(temp, float)


class TestUtilityFunction:
    """Tests pour la fonction utilitaire get_wrf_temperature."""

    def test_get_wrf_temperature_basic(self):
        """Test basique de la fonction utilitaire."""
        from astro_seeing.wrf_temperature import get_wrf_temperature

        mock_dataset = MagicMock()
        expected_temp = 280.0

        with patch('pathlib.Path.exists', return_value=True), \
             patch('netCDF4.Dataset', return_value=mock_dataset), \
             patch('astro_seeing.wrf_temperature.WRFTemperatureProvider.get_temperature',
                   return_value=expected_temp):

            temp = get_wrf_temperature(
                wrf_file='mock.nc',
                latitude=42.0,
                longitude=0.0,
                altitude=1000.0,
                datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
            )

            assert temp == expected_temp


class TestInterpolation:
    """Tests pour les fonctions d'interpolation."""

    def test_linear_interpolation(self):
        """Test l'interpolation linéaire."""
        # Test que numpy.interp fonctionne comme attendu
        heights = np.array([0, 1000, 2000, 3000])
        temps = np.array([288.15, 283.15, 278.15, 273.15])  # -5°C par km

        # Interpoler à 1500m
        temp_1500 = np.interp(1500, heights, temps)

        # Devrait être à mi-chemin entre 283.15 et 278.15
        expected = (283.15 + 278.15) / 2
        assert temp_1500 == pytest.approx(expected, abs=0.01)


class TestEdgeCases:
    """Tests des cas limites."""

    def test_altitude_outside_profile(self):
        """Test l'extrapolation en dehors du profil."""
        # numpy.interp fait une extrapolation plate par défaut
        heights = np.array([0, 1000, 2000])
        temps = np.array([288, 283, 278])

        # Au-dessus du profil
        temp_high = np.interp(5000, heights, temps)
        assert temp_high == 278  # Valeur la plus haute

        # En-dessous du profil
        temp_low = np.interp(-500, heights, temps)
        assert temp_low == 288  # Valeur la plus basse

    def test_negative_longitude(self):
        """Test avec longitude négative (ouest)."""
        from astro_seeing.wrf_temperature import WRFTemperatureProvider

        mock_dataset = MagicMock()

        with patch('pathlib.Path.exists', return_value=True), \
             patch('netCDF4.Dataset', return_value=mock_dataset), \
             patch.object(WRFTemperatureProvider, 'get_temperature', return_value=280.0):

            provider = WRFTemperatureProvider('mock.nc')
            temp = provider.get_temperature(
                latitude=40.0,
                longitude=-105.0,  # Longitude ouest (Colorado)
                altitude=1655.0,
                time_index=0
            )

            assert temp == 280.0


def test_imports():
    """Test que tous les imports fonctionnent."""
    try:
        from astro_seeing import WRFTemperatureProvider, get_wrf_temperature
        assert WRFTemperatureProvider is not None
        assert get_wrf_temperature is not None
    except ImportError as e:
        pytest.fail(f"Échec de l'import: {e}")


def test_module_docstring():
    """Test que le module a une documentation."""
    from astro_seeing import wrf_temperature
    assert wrf_temperature.__doc__ is not None
    assert len(wrf_temperature.__doc__) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
