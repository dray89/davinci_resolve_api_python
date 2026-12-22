class Gallery:

    def __init__(self, project= None):
        self.project = project
        self.gallery = project.GetGallery()
        self.davinci = None
        self.project_manager = None
        self.media_pool = None
        self.timeline = None
        self.config_file_path = None
        self.config = None
        self.dvr_logger = None
        self.exc_manager = None
        self.timestamp = None
        self.date = None
        

    def create_gallery_power_grade_album(self, album_name: str):
        return self.gallery.CreateGalleryPowerGradeAlbum(album_name)

    def create_gallery_still_album(self, album_name: str):
        return self.gallery.CreateGalleryStillAlbum(album_name)

    def get_current_still_album(self):
        return self.gallery.GetCurrentStillAlbum()

    def get_gallery_power_grade_albums(self):
        return self.gallery.GetGalleryPowerGradeAlbums()

    def get_gallery_still_albums(self):
        return self.gallery.GetGalleryStillAlbums()

    def get_album_name(self, album):
        return self.gallery.GetAlbumName(album)

    def set_album_name(self, album, name: str):
        return self.gallery.SetAlbumName(album, name)

    def set_current_still_album(self, album):
        return self.gallery.SetCurrentStillAlbum(album)

    def print_gallery_info(self):
        return self.gallery.Print()

    def delete_still(self, still):
        return self.gallery.DeleteStill(still)

    def export_stills(self, stills, export_path: str):
        return self.gallery.ExportStills(stills, export_path)

    def get_label(self, still):
        return self.gallery.GetLabel(still)

    def get_stills(self, album=None):
        return self.gallery.GetStills(album)

    def import_stills(self, import_path: str):
        return self.gallery.ImportStills(import_path)

    def print(self):
        return self.gallery.Print()

    def set_label(self, still, label: str):
        return self.gallery.SetLabel(still, label)


       
