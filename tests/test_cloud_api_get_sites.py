"""
Test pyacli.cloud_api MEO site methods
"""

import os
from unittest.mock import patch
from .test_cloud_api_base import CloudAPITestBase


class TestCloudAPISites(CloudAPITestBase):
    """
    Test Cloud API site-related methods
    """

    def test_filter_sites_statuses(self):
        """An empty filter includes every site. An active filter requires a match."""
        # pylint: disable=protected-access
        sites = [
            {"name": "site1", "id": "1", "status": "ready"},
            {"name": "site2", "id": "2", "status": "marked-for-deletion"},
            {"name": "site3", "id": "3"},
        ]
        self.assertEqual(
            self.cloud_api._filter_sites(sites, (), []),
            {"site1": "1", "site2": "2", "site3": "3"},
        )
        self.assertEqual(
            self.cloud_api._filter_sites(sites, (), ["ready", "marked-for-deletion"]),
            {"site1": "1", "site2": "2"},
        )

    @patch("subprocess.Popen")
    def test_get_sites_all_success(self, mock_popen):
        """
        Test for success trying to get a list of sites
        """
        with open(
            os.path.join(self.cwd, "mocks/cloud_api/api_codebases_sites-list.json"),
            "rb",
        ) as f:
            file = f.read()
            mock_process_sites = self.create_mock_process(0, file)

        mock_popen.return_value = mock_process_sites

        sites = self.cloud_api.get_meo_sites(
            "13d225e3-70cd-4430-9866-e08c8ae02662",
        )
        self.assertEqual(
            sites,
            {
                "site1": "332406e6-89c5-4155-8a09-ca64097550d6",
                "site2": "1b70caa3-c4f9-40df-848f-e76d4c6a31d7",
                "site3": "cf25e3b0-8221-4e07-940f-f79816d45687",
            },
        )

    @patch("subprocess.Popen")
    def test_get_sites_one_success(self, mock_popen):
        """
        Test for success trying to get a site marked for deletion by name
        """
        with open(
            os.path.join(self.cwd, "mocks/cloud_api/api_codebases_sites-list.json"),
            "rb",
        ) as f:
            file = f.read()
            mock_process_sites = self.create_mock_process(0, file)

        mock_popen.return_value = mock_process_sites

        sites = self.cloud_api.get_meo_sites(
            "13d225e3-70cd-4430-9866-e08c8ae02662", "site3"
        )
        self.assertEqual(sites, {"site3": "cf25e3b0-8221-4e07-940f-f79816d45687"})

    @patch("subprocess.Popen")
    def test_get_sites_failure(self, mock_popen):
        """
        Test for failure getting an unknown site
        """
        with open(
            os.path.join(self.cwd, "mocks/cloud_api/api_codebases_sites-list.json"),
            "rb",
        ) as f:
            file = f.read()
            mock_process_sites = self.create_mock_process(0, file)

        mock_popen.return_value = mock_process_sites

        with self.assertRaises(ValueError) as e:
            self.cloud_api.get_meo_sites(
                "13d225e3-70cd-4430-9866-e08c8ae02662", "badsite"
            )
        self.assertEqual(str(e.exception), "Site(s) not found: badsite")

    @patch("subprocess.Popen")
    def test_get_sites_installed_all_success(self, mock_popen):
        """
        Test for success trying to get a list of site instances for a MEO environment
        """
        with open(
            os.path.join(
                self.cwd, "mocks/cloud_api/api_codebases_environments-list.json"
            ),
            "rb",
        ) as f:
            file = f.read()
            mock_process_environments = self.create_mock_process(0, file)
        with open(
            os.path.join(self.cwd, "mocks/cloud_api/api_environments_sites-list.json"),
            "rb",
        ) as f:
            file = f.read()
            mock_process_sites = self.create_mock_process(0, file)

        mock_popen.side_effect = [
            mock_process_environments,
            mock_process_sites,
        ]

        sites_installed, environment = self.cloud_api.get_meo_sites_installed(
            "13d225e3-70cd-4430-9866-e08c8ae02662", "Prod"
        )
        self.assertEqual(
            sites_installed,
            {
                "site1": "332406e6-89c5-4155-8a09-ca64097550d6",
                "site2": "1b70caa3-c4f9-40df-848f-e76d4c6a31d7",
            },
        )
        self.assertEqual(environment, "b700df4a-ca0d-4372-9f5d-2960c5745930")

    @patch("subprocess.Popen")
    def test_get_sites_installed_one_success(self, mock_popen):
        """
        Test for success trying to get a single site instance for a MEO environment
        """
        with open(
            os.path.join(
                self.cwd, "mocks/cloud_api/api_codebases_environments-list.json"
            ),
            "rb",
        ) as f:
            file = f.read()
            mock_process_environments = self.create_mock_process(0, file)
        with open(
            os.path.join(self.cwd, "mocks/cloud_api/api_environments_sites-list.json"),
            "rb",
        ) as f:
            file = f.read()
            mock_process_sites = self.create_mock_process(0, file)

        mock_popen.side_effect = [
            mock_process_environments,
            mock_process_sites,
        ]

        sites_installed, _ = self.cloud_api.get_meo_sites_installed(
            "13d225e3-70cd-4430-9866-e08c8ae02662", "Prod", "site2"
        )
        self.assertEqual(len(sites_installed), 1)
        self.assertEqual(
            sites_installed.get("site2"), "1b70caa3-c4f9-40df-848f-e76d4c6a31d7"
        )

    @patch("subprocess.Popen")
    def test_get_sites_installed_failure(self, mock_popen):
        """
        Test for failure when requesting a site marked for deletion and an unknown site
        """
        with open(
            os.path.join(
                self.cwd, "mocks/cloud_api/api_codebases_environments-list.json"
            ),
            "rb",
        ) as f:
            file = f.read()
            mock_process_environments = self.create_mock_process(0, file)
        with open(
            os.path.join(self.cwd, "mocks/cloud_api/api_environments_sites-list.json"),
            "rb",
        ) as f:
            file = f.read()
            mock_process_sites = self.create_mock_process(0, file)

        mock_popen.side_effect = [
            mock_process_environments,
            mock_process_sites,
        ]
        with self.assertRaises(ValueError) as e:
            self.cloud_api.get_meo_sites_installed(
                "13d225e3-70cd-4430-9866-e08c8ae02662", "Prod", "site3", "badsite"
            )
        self.assertEqual(str(e.exception), "Site(s) not found: site3, badsite")
