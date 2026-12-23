from django.db import models


# Create your models here.
class Designs(models.Model):
    design_id = models.CharField(primary_key=True)
    b_ramp_angle = models.FloatField(db_column='B_Ramp_Angle', blank=True, null=True)  # Field name made lowercase.
    b_diffusor_angle = models.FloatField(db_column='B_Diffusor_Angle', blank=True, null=True)  # Field name made lowercase.
    b_trunklid_angle = models.FloatField(db_column='B_Trunklid_Angle', blank=True, null=True)  # Field name made lowercase.
    c_side_mirrors_rotation = models.FloatField(db_column='C_Side_Mirrors_Rotation', blank=True, null=True)  # Field name made lowercase.
    d_rear_window_inclination = models.FloatField(db_column='D_Rear_Window_Inclination', blank=True, null=True)  # Field name made lowercase.
    d_winscreen_inclination = models.FloatField(db_column='D_Winscreen_Inclination', blank=True, null=True)  # Field name made lowercase.
    c_side_mirrors_translate_x = models.FloatField(db_column='C_Side_Mirrors_Translate_X', blank=True, null=True)  # Field name made lowercase.
    c_side_mirrors_translate_z = models.FloatField(db_column='C_Side_Mirrors_Translate_Z', blank=True, null=True)  # Field name made lowercase.
    d_winscreen_length = models.FloatField(db_column='D_Winscreen_Length', blank=True, null=True)  # Field name made lowercase.
    d_rear_window_length = models.FloatField(db_column='D_Rear_Window_Length', blank=True, null=True)  # Field name made lowercase.
    e_a_b_c_pillar_thickness = models.FloatField(db_column='E_A_B_C_Pillar_Thickness', blank=True, null=True)  # Field name made lowercase.
    g_trunklid_curvature = models.FloatField(db_column='G_Trunklid_Curvature', blank=True, null=True)  # Field name made lowercase.
    g_trunklid_length = models.FloatField(db_column='G_Trunklid_Length', blank=True, null=True)  # Field name made lowercase.
    h_front_bumper_curvature = models.FloatField(db_column='H_Front_Bumper_Curvature', blank=True, null=True)  # Field name made lowercase.
    h_front_bumper_length = models.FloatField(db_column='H_Front_Bumper_Length', blank=True, null=True)  # Field name made lowercase.
    f_door_handles_thickness = models.FloatField(db_column='F_Door_Handles_Thickness', blank=True, null=True)  # Field name made lowercase.
    f_door_handles_z_position = models.FloatField(db_column='F_Door_Handles_Z_Position', blank=True, null=True)  # Field name made lowercase.
    e_fenders_arch_offset = models.FloatField(db_column='E_Fenders_Arch_Offset', blank=True, null=True)  # Field name made lowercase.
    a_car_length = models.FloatField(db_column='A_Car_Length', blank=True, null=True)  # Field name made lowercase.
    f_door_handles_x_position = models.FloatField(db_column='F_Door_Handles_X_Position', blank=True, null=True)  # Field name made lowercase.
    a_car_width = models.FloatField(db_column='A_Car_Width', blank=True, null=True)  # Field name made lowercase.
    a_car_roof_height = models.FloatField(db_column='A_Car_Roof_Height', blank=True, null=True)  # Field name made lowercase.
    a_car_green_house_angle = models.FloatField(db_column='A_Car_Green_House_Angle', blank=True, null=True)  # Field name made lowercase.
    std_cd = models.FloatField(db_column='Std Cd', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    average_cl = models.FloatField(db_column='Average Cl', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    std_cl = models.FloatField(db_column='Std Cl', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    average_cl_f = models.FloatField(db_column='Average Cl_f', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    std_cl_f = models.FloatField(db_column='Std Cl_f', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    average_cl_r = models.FloatField(db_column='Average Cl_r', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    std_cl_r = models.FloatField(db_column='Std Cl_r', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters.
    frontal_area_m2_field = models.FloatField(db_column='Frontal Area (m²)', blank=True, null=True)  # Field name made lowercase. Field renamed to remove unsuitable characters. Field renamed because it ended with '_'.
    drag_value = models.FloatField(db_column='Drag_Value', blank=True, null=True)  # Field name made lowercase.
    split = models.CharField(blank=True, null=True)
    body_type = models.CharField(blank=True, null=True)
    underbody_type = models.CharField(blank=True, null=True)
    wheels_type = models.CharField(blank=True, null=True)
    has_mirrors = models.BooleanField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'designs'

class ReferencesCars(models.Model):
    pk = models.CompositePrimaryKey('make', 'model', 'year')
    make = models.CharField()
    model = models.CharField()
    year = models.IntegerField()
    cd = models.FloatField(blank=True, null=True)
    frontal_area = models.FloatField(blank=True, null=True)
    source = models.CharField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'references_cars'