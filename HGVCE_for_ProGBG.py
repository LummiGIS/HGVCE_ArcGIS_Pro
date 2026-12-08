'''
_________________________________________________________________________________________________

Script Name: Valley Bottom Classification (including Break-in-Slope (BiS), Q100 flood level, and
hillslope steepness calculators)
Description: This model classifies the valley bottoms and hillslopes at stream-segment scale in
        1. Evaluates the 100 year flood using a reach averaged Manning's equation algorithm.
        2. Selects the points of greatest concavity in the valley bottom or "Break-in-Slope"
        3. Clips the BiS layer by the Q100 layer leaving a geomorphically and hydrologically
           defined valley bottom
        4. Evaluates the slope of adjacent hillsides and categorizes each side of every segment
        5. Combines all the valley bottom and hillslope information to classify the characteristics
           of the fluvial riparian zone for each stream segment
The following files are required:
        1. A shapefile of all stream segments to be analyzed (with stream lines divided at junction
           nodes and at changes in average-slope class)  NOTE: these must come from a DEM, not
            bluelines
        2. The filled-DEM that was the source of the stream delineation
        3. An estimated Manning's roughness value

Updated for: ArcGIS Pro & Python 3 (Pure native file I/O, no CSV library dependency)
__________________________________________________________________________________________________
'''

import sys
import os
import string
import random
import time
import locale
from datetime import datetime, date

import arcpy
from arcpy import env
from arcpy.sa import *

########################added sys and traceback for error handling. GBG
import sys
import traceback
arcpy.env.overwriteOutput = True

try:
    

    print('running now')
    
    # Check out necessary licenses
    if arcpy.CheckExtension("Spatial") == "Available":
        arcpy.CheckOutExtension("Spatial")
    else:
        arcpy.AddError("Spatial Analyst license is unavailable.")
        sys.exit()
    
    if arcpy.CheckExtension("3D") == "Available":
        arcpy.CheckOutExtension("3D")
    else:
        arcpy.AddError("3D Analyst license is unavailable.")
        sys.exit()
    
    # Set Overwrite Output
    env.overwriteOutput = True
    #################################################fixed this datetime.now() to datetime.datetime.now() GBG
    thentime = datetime.datetime.now() # used to note start time of model run
    
    # ##############################################################
    
    print ('B. Establish input parameter values.')
    
    print('Setting up parameters for model...')
    
    #userworkspace    = sys.argv[1]         # Folder used to store data
    #valley_section   = sys.argv[2]         # Set the input shape file
    #inDEM            = sys.argv[3]         # Filled DEM 
    #da_km            = sys.argv[4]         # Flow accumulation in km2
    #strm_cells       = sys.argv[5]         # Raster stream cells
    #start_ARCID      = int(sys.argv[6])    # Set to zero to start at beginning
    #seg_max          = int(sys.argv[7])    # Number of segments to evaluate in this model run
    #Q100_raster      = sys.argv[8]         # Raster of Q100 stream cell values
    #Q_tol            = float(sys.argv[9])   # Adjustment for certainty of Q100
    #mannings_n       = float(sys.argv[10])  # Estimated Manning's roughness value
    #alpha            = float(sys.argv[11])  # coefficient - BF channel width coefficients (from Faustini/WEMAP)
    #beta             = float(sys.argv[12])  # exponent - BF channel width coefficients (from Faustini/WEMAP)
    #hill_buff_dist   = float(sys.argv[13])  # Distance beyond Hydro-Geo valley bottom to evaluate hill slopes
    #class2           = float(sys.argv[14])  # Upper hillslope slope threshold (i.e. 0.30 = 30%)
    #class1           = float(sys.argv[15])  # Lower Hillslope slope threshold
    #debris_RO        = float(sys.argv[16])  # Input from user
    #glacial_min_elev = float(sys.argv[17])  # Lower limit of glacial influence
    
    
    #These are the values from the original script.....
    
    userworkspace    = r"C:\gTemp\H_Test"        # Folder used to store data
    valley_section   = r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\Routt_W\valley_segsGBG.shp'        # Set the input shape file
    inDEM            = r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\Routt_W\filled_dem.img'        # Filled DEM 
    da_km            = r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\Routt_W\da_km2.img'       # Flow accumulation in km2
    strm_cells       = r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\Routt_W\strm_net.img'       # Raster stream cells
    start_ARCID      = 0    # Set to zero to start at beginning
    seg_max          = 100   # Number of segments to evaluate in this model run
    Q100_raster      = r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\Routt_W\q100_cfs2'       # Raster of Q100 stream cell values
    Q_tol            = 0.2  # Adjustment for certainty of Q100
    mannings_n       = 0.03 # Estimated Manning's roughness value
    alpha            = 2.12  # coefficient - BF channel width coefficients (from Faustini/WEMAP)
    beta             = 0.27  # exponent - BF channel width coefficients (from Faustini/WEMAP)
    hill_buff_dist   = 150  # Distance beyond Hydro-Geo valley bottom to evaluate hill slopes
    class2           = 0.7  # Upper hillslope slope threshold (i.e. 0.30 = 30%)
    class1           = 0.3  # Lower Hillslope slope threshold
    debris_RO        = 15  # Input from user
    glacial_min_elev = 2500  # Lower limit of glacial influence
    
    
    inShapeFile = r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\TestWorkspace\temp\hill_cut_final.shp'
    out_feature_class =  r'\\libc.lummi-nsn.net\libcdfs\GISPublic\GerryG\Python3\HGVCE\TestWorkspace\temp\hill_cut_final_singlepart.shp'
        
    
    
    print(f'  valley_section= {valley_section}')
    print(f'  inDEM = {inDEM}')
    print(f'  da_km = {da_km}')
    print(f'  strm_cells = {strm_cells}')
    print(f'  start_ARCID = {start_ARCID}')
    print(f'  seg_max = {seg_max}')
    print(f'  mannings_n = {mannings_n}')
    print(f'  alpha = {alpha}')
    print(f'  beta = {beta}')
    print(f'  hill_buff_dist = {hill_buff_dist}')
    print(f'  Q_tol = {Q_tol}')
    print(f'  class2 = {class2}')
    print(f'  class1 = {class1}')
    print(f'  debris_RO = {debris_RO}')
    print(f'  glacial_min_elev = {glacial_min_elev}')
    print(f'  Q100_raster = {Q100_raster}')
    print()
    
    print('Create userworkspace and userworkspace/temp directories')

    os.makedirs(userworkspace, exist_ok=True)

    
    env.workspace = userworkspace
    print(f'  Workspace is: {env.workspace}')
    
    temp_dir = os.path.join(userworkspace, 'temp')

    os.makedirs(temp_dir, exist_ok=True)

    
    arcpy.AddMessage(arcpy.GetMessages(2))
    
    # Additional General settings for model run
    env.snapRaster = inDEM   # Snap all created rasters to inDEM
    inBasename = 'Seg'      # Basename of files (keep below 3 char)
    
    tempCellSize = 10.0
    env.cellSize = tempCellSize
    
    # Reset Extent to full Extent of DEM
    dataset = arcpy.Describe(inDEM)
    tempExtent = dataset.extent
    env.extent = tempExtent
    
    # ###########################################################################
    
    print('C. Create channel raster and channel bankfull-width shapefile')
    
    strm_accum = os.path.join(temp_dir, 'strm_accum')
    strm_power = os.path.join(temp_dir, 'strm_power')
    strm_wdth  = os.path.join(userworkspace, 'strm_wdth')
    
    #GBG- for decoding I added these if else to speed up things if the data already exists...
    
    if arcpy.Exists(strm_accum):
        pass
    else:
        outExtract = ExtractByMask(da_km, strm_cells)
        outExtract.save(strm_accum)
    
    if arcpy.Exists(strm_power):
        pass
    else:
        outPower = Power(strm_accum, beta)
        outPower.save(strm_power)
        
    if arcpy.Exists(strm_wdth):
        pass
    else:
        outTimes = Times(strm_power, alpha)
        outTimes.save(strm_wdth)

    
    # #############################################################################
    
    print('D. Calculate Slope for entire DEM')
    ALL_slp_pct = os.path.join(temp_dir, 'ALL_slp_pct')
    ALL_slp_100 = os.path.join(temp_dir, 'ALL_slp_100')
    
    #GBG- for decoding I added these if else to speed up things if the data already exists...
    
    if arcpy.Exists(ALL_slp_pct):
        pass
    else:
        outSlope = Slope(inDEM, "PERCENT_RISE", 1)
        outSlope.save(ALL_slp_pct)
    
    if arcpy.Exists(ALL_slp_100):
        pass
    else:
        outSlp100 = Raster(ALL_slp_pct) / 100.0
        outSlp100.save(ALL_slp_100)
    
    # #############################################################################
    
    print('E. Extract individual stream segments from comprehensive stream segment shapefile')
    
    inShapeFile = valley_section
    
    
    
    #GBG changed arcid to FID for cursor...
    inField = "FID"                       
    
    s_length_dict = {}         
    iter_ARCID_dict = {}        
    slope_class_dict = {}       
    
    print("\nStarting separation of stream segments...")
    print(f"  Input shape file: {inShapeFile}")
    print(f"  Field to be used for separating shapes: {inField}")
    
    n = 0
    fields = [inField, "GRID_CODE", "SLength"]
    with arcpy.da.SearchCursor(inShapeFile, fields) as cursor1:
        for row1 in cursor1:
            if n >= seg_max and start_ARCID == 1:
                print("  EARLY OUT: Met preset stream segment limit")
                break
            val = row1[0]
            slope_class = row1[1]
            val_s = f"{val:05d}"
            select_exp = f"{inField} = {val}"
            outShapeFile = os.path.join(temp_dir, f'S_{inBasename}{val_s}.shp')
            
        
            arcpy.analysis.Select(inShapeFile, outShapeFile, select_exp)
        
    
            temp_length = row1[2]
            s_length_dict[val_s] = temp_length
            iter_ARCID_dict[n] = val
            slope_class_dict[val_s] = slope_class
            n += 1
    
    print(f'  FINISHED separation of {n} stream segments')    
    
    # #############################################################################
    
    print('F. Build cutlines to separate right and left hillslopes of stream segments')
    
    print('\nPreparing cut lines for hillslopes of 1st order streams')
    inputlines = valley_section
    textfile = os.path.join(temp_dir, 'Segment_Extension.txt')
    outputlines = os.path.join(temp_dir, 'valley_extension.shp')
    ext_distance = 2.5 * hill_buff_dist
    
    print(f"  Extension distance = {ext_distance}")
    
    if os.path.exists(textfile):
        try:
            os.remove(textfile)
        except Exception:
            pass
    
    with open(textfile, 'a') as f:
        f.write("polyline\n")
    
    n = 0
    with arcpy.da.SearchCursor(inputlines, ["FID", "SHAPE@"]) as cursor6:
        for row6 in cursor6:
            if n >= seg_max and start_ARCID == 1:
                print("  EARLY OUT: Met preset stream segment limit")
                break
            val = row6[0]
            feat = row6[1]
            
            firstpoint = feat.firstPoint
            lastpoint = feat.lastPoint
            midpoint = feat.centroid
    
            startx, starty = float(firstpoint.X), float(firstpoint.Y)
            endx, endy = float(lastpoint.X), float(lastpoint.Y)
            midx, midy = float(midpoint.X), float(midpoint.Y)
    
            # Add 'End' line    
            if endy == midy or endx == midx:
                if endy == midy:
                    y1 = endy 
                    y2 = endy 
                    x1 = endx 
                    x2 = endx + ext_distance if endx > midx else endx - ext_distance
                if endx == midx:
                    y1 = endy 
                    x1 = endx 
                    x2 = endx 
                    y2 = endy + ext_distance if endy > midy else endy - ext_distance
            else:
                m = ((endy - midy) / (endx - midx))
                if endy > midy and endx > midx:
                    y1, y2 = endy, endy + (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = endx, endx + (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                elif endy < midy and endx > midx:
                    y1, y2 = endy, endy - (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = endx, endx + (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                elif endy < midy and endx < midx:
                    y1, y2 = endy, endy - (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = endx, endx - (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                elif endy > midy and endx < midx:
                    y1, y2 = endy, endy + (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = endx, endx - (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                else:
                    print("  ERROR - somewhere in end line")
                
            with open(textfile, 'a') as f:
                thestring = f"{val} 0\n0 {x1} {y1}\n1 {x2} {y2}\n"
                f.write(thestring)
    
            # Add 'Start' line    
            if starty == midy or startx == midx:
                if starty == midy:
                    y1 = starty 
                    y2 = starty 
                    x1 = startx 
                    x2 = startx + ext_distance if startx > midx else startx - ext_distance
                if startx == midx:
                    y1 = starty 
                    x1 = startx 
                    x2 = startx 
                    y2 = starty + ext_distance if starty > midy else starty - ext_distance
            else:
                m = ((starty - midy) / (startx - midx))
                if starty > midy and startx > midx:
                    y1, y2 = starty, starty + (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = startx, startx + (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                elif starty < midy and startx > midx:
                    y1, y2 = starty, starty - (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = startx, startx + (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                elif starty < midy and startx < midx:
                    y1, y2 = starty, starty - (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = startx, startx - (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                elif starty > midy and startx < midx:
                    y1, y2 = starty, starty + (((ext_distance**2.0) / (1 + ((1/m)**2.0)))**(0.5))
                    x1, x2 = startx, startx - (((ext_distance**2.0) / (1 + (m**2.0)))**(0.5))
                else:
                    print("ERROR - somewhere in start line")
                
            with open(textfile, 'a') as f:
                thestring = f"{val} 0\n0 {x1} {y1}\n1 {x2} {y2}\n"
                f.write(thestring)
            
            n += 1
    
    with open(textfile, 'a') as f:
        f.write("END")
        
    #GBG AI slop or some missed code when I removed all of the error handlers for each section?
    #msgUnknownDataType = " is not a valid datatype. Datatype must be point, multipoint, polyline or polygon."
    #msgErrorCreatingPoint = "Error creating point %s on feature %s"
    
    def createPoint(pnt, geometry, sepchar='.'):
        pnt.id = geometry[0]
        pnt.X = float(geometry[1])
        pnt.Y = float(geometry[2])
        if len(geometry) > 3 and geometry[3] != f"1{sepchar}#QNAN":
            pnt.Z = float(geometry[3])
        if len(geometry) > 4 and geometry[4] != f"1{sepchar}#QNAN":
            pnt.M = float(geometry[4])
        return pnt
   
    

    inputTxtFile = open(textfile, 'r')
    fileSepChar = "."
    outputFC = outputlines
    outputSR = arcpy.Describe(valley_section).spatialReference

    inDataType = inputTxtFile.readline().replace("\n", "").lower()
    dataTypes = ["point", "multipoint", "polyline", "polygon"]
    
    if inDataType.lower() not in dataTypes:
        raise Exception(f"{inDataType}{msgUnknownDataType}")

    outFolder, outName = os.path.split(outputFC)
    arcpy.management.CreateFeatureclass(outFolder, outName, inDataType.upper(), spatial_reference=outputSR)
    
    idfield = "ARCID"
    arcpy.management.AddField(outputFC, idfield, "LONG")
    
    rows = arcpy.da.InsertCursor(outputFC, ["SHAPE@", idfield])
    pnt = arcpy.Point()
    pntarray = arcpy.Array()
    partarray = arcpy.Array()

    locale.setlocale(locale.LC_ALL, '')
    sepchar = locale.localeconv()['decimal_point']

    featid = 0
    lineno = 1
    for line in inputTxtFile.readlines():
        lineno += 1
        values = line.replace("\n", "").replace(fileSepChar, sepchar).split(" ")

        if inDataType == "point" and values[0].lower() != "end":
            pnt = createPoint(pnt, values, sepchar)
            rows.insertRow([pnt, int(values[0])])

        elif inDataType == "polyline" or inDataType == "polygon":
            if (len(values) == 2 and float(values[1]) == 0 and lineno != 2) or values[0].lower() == "end":
                partarray.add(pntarray)
                if inDataType == "polyline":
                    poly = arcpy.Polyline(partarray, outputSR)
                else:
                    poly = arcpy.Polygon(partarray, outputSR)
                
                rows.insertRow([poly, featid if values[0].lower() == "end" else int(values[0])])
                if values[0].lower() != "end":
                    featid = int(values[0])
                partarray.removeAll()
                pntarray.removeAll()
            elif (len(values) == 2 and float(values[1]) > 0) or values[0].lower() == "interiorring":
                partarray.add(pntarray)
                pntarray.removeAll()
            elif len(values) > 2:
                pnt = createPoint(pnt, values, sepchar)
                pntarray.add(pnt)
            elif (len(values) == 2 and lineno == 2):
                featid = int(values[0])

    inputTxtFile.close()
    del rows
    

    
    print('  Finished creating shapefile from Extensions.')    
    

    hill_cut_merge = os.path.join(temp_dir, 'hill_cut_merge.shp')
    hill_cut_final = os.path.join(temp_dir, 'hill_cut_final.shp')

    arcpy.management.Merge([inputlines, outputlines], hill_cut_merge)
    arcpy.management.Dissolve(hill_cut_merge, hill_cut_final, "ARCID")

    
    # ###############################################################
    
    print('G. Extract individual cutlines from comprehensive cutline shapefile')
    
    
    inShapeFile = hill_cut_final
    
 
    arcpy.management.MultipartToSinglepart(inShapeFile, out_feature_class)
    
    
    inShapeFile = out_feature_class
    
                     
    
    
    print("\nStarting separation of hillslope cut lines...")
    #print(f"  Input shape file: {inShapeFile}")
    #print(f"  Field to be used for separating shapes: {inField}")

    n = 0
    with arcpy.da.SearchCursor(inShapeFile, ["OID@"]) as cursor5:
        for row in cursor5:
            if n >= seg_max and row[0] == 1:
                print("  EARLY OUT: Met preset stream segment limit")
                break
            val = row[0]
            val_s = f"{val:05d}"
            select_exp = f"{inField} = {val}"
            outShapeFile = os.path.join(temp_dir, f'CL_{inBasename}{val_s}.shp')
            
            try:
                arcpy.analysis.Select(inShapeFile, outShapeFile, select_exp)
            except Exception:
                print(f"ERROR - Could not create {outShapeFile}")
                break

            n += 1
    
    
    print('\nBegin determination of the valley bottom for each valley block')
    
    # #################################################################################
    
    print('H. Allocate sections of basin to each stream segment using Euclidean Allocation')
    

    valley_bl_ra = os.path.join(temp_dir, 'valley_bl_ra')
    valley_bl_sh = os.path.join(temp_dir, 'valley_bl_sh.shp')
    valley_block_sq = os.path.join(temp_dir, 'valley_block_sq.shp')
    valley_block = os.path.join(userworkspace, 'valley_block.shp')
    inField = "GRIDCODE"

    outEuc = EucAllocation(valley_section, cell_size=tempCellSize)
    outEuc.save(valley_bl_ra)

    arcpy.conversion.RasterToPolygon(valley_bl_ra, valley_bl_sh, "NO_SIMPLIFY", "VALUE") 
    arcpy.management.Dissolve(valley_bl_sh, valley_block_sq, inField)

    

    inDEM_1 = os.path.join(temp_dir, 'inDEM_1')
    inDEM_sh = os.path.join(temp_dir, 'inDEM_sh.shp')

    outReclass = Reclassify(inDEM, "Value", RemapRange([[0.000000, 5000.000000, 1]]), "NODATA")
    outReclass.save(inDEM_1)
    
    arcpy.conversion.RasterToPolygon(inDEM_1, inDEM_sh, "NO_SIMPLIFY", "VALUE")
    arcpy.analysis.Clip(valley_block_sq, inDEM_sh, valley_block)


    
    # #######################################################################
    
    print('I. Extract individual valley blocks from comprehensive valley blocks shapefile')
    
    
    inShapeFile = valley_block

    
    
    inField = "GRIDCODE"             
    
    print(f"  Input shape file: {inShapeFile}")
    print(f"  Field to be used for separating shapes: {inField}")
    
    step_ARCID = 0
    d = 0
    if start_ARCID > 1:
        print(f"  NOTICE - NOT starting at beginning, starting with ARCID {start_ARCID}")
    
    m = 0 
    
    
    #added 12/8/2026 to see if this helps with the can't delete error....
    time.sleep(5)
    with arcpy.da.SearchCursor(inShapeFile, [inField]) as cursor2:
        
        
        
        print('problem counter m = ', str(m))
        for row2 in cursor2:
            val = row2[0]
            if iter_ARCID_dict.get(d, 0) < start_ARCID:
                d += 1
                continue
            print('problem_counter d = ',str(d))   

            print("top loop")
            if m >= seg_max:
                print("\n**********Met preset stream segment limit***********")
                break

            dataset = arcpy.Describe(inDEM)
            env.extent = dataset.extent
            
            with open('last-segment.txt', 'w+') as f_last:
                f_last.write(str(int(val + 1)))
                
            val_s = f"{int(val):05d}"
            select_exp = f"{inField} = {val}"

            outShapeFile = os.path.join(temp_dir, 'block.shp')
            stream_segment = os.path.join(temp_dir, f'S_{inBasename}{val_s}.shp')
            
       
            arcpy.analysis.Select(inShapeFile, outShapeFile, select_exp)
            print('----------------------------')
            print(f"Valley Block - {outShapeFile} exported for {val_s}")
        

            dataset = arcpy.Describe(outShapeFile)
            env.extent = dataset.extent
            
            # ##############################################################################
            
            print ('J.Extract DEM and hillslopes by valley block')
            outDEM = os.path.join(temp_dir, 'outDEM')
            outExtMask = ExtractByMask(inDEM, outShapeFile)
            outExtMask.save(outDEM)

            slope_pct_100 = os.path.join(temp_dir, 'slope_pct_100')
            outExtMaskSlp = ExtractByMask(ALL_slp_100, outShapeFile)
            outExtMaskSlp.save(slope_pct_100)
            
            # #############################################################################
            
            print("K. Calculate flood depth and extent of Q100+ using Manning's equation")
            print('  Calculating Q100 for stream block...')  

            #retrieve stream lenght from dictionary...
            s_length = float(s_length_dict[val_s])
            print(f'    Stream Length = {str(s_length)[:8]}')
       

            Q100_stream = os.path.join(temp_dir, 'Q100_stream')
            outExtQ100 = ExtractByMask(Q100_raster, stream_segment)
            outExtQ100.save(Q100_stream)
            
            #pull q100 value for each segment from q100 raster...
            Q100 = float(arcpy.management.GetRasterProperties(Q100_stream, "MAXIMUM").getOutput(0))
            print(f'    Q100 = {str(Q100)[:6]}')
            if Q100 == 0.0:
                print("    ERROR reading Q100 raster, Q100 set to 20 m3/s")
                Q100 = 20.0        

            diff_tol = 0.15         
            n = 0                   
            Q_calc = 0.0            
            Volume = 0.0
            Q_est = Q100 * Q_tol    
            flood_depth = 0.208 * (Q_est**0.428)      
            
            print(f"    Starting Flood Depth {str(flood_depth)[:5]}")
            Q_diff = abs((Q_est - Q_calc) / Q_est)  

            #Initialize datasets calculated in this step...
            file_loc = os.path.join(temp_dir, f'SV_{val_s}.txt')
            flood_raster = os.path.join(temp_dir, f'F_{inBasename}{val_s}')
            s_dem = os.path.join(temp_dir, 's_dem')

            #Extract stream DEM and calculate slope using rise-over-run...
            outExtSDEM = ExtractByMask(outDEM, stream_segment)
            outExtSDEM.save(s_dem)
            
            elev_min = float(arcpy.management.GetRasterProperties(s_dem, "MINIMUM").getOutput(0))
            elev_max = float(arcpy.management.GetRasterProperties(s_dem, "MAXIMUM").getOutput(0))
            slope = (elev_max - elev_min) / s_length
            print(f'    elev_min = {elev_min} elev_max = {elev_max} slope = {str(slope)[:6]}')
            
            if slope == 0:
                slope = 0.001

            flagForContinue = False
            
            while (Q_diff > diff_tol):

                if n >= 12:
                    print("  EARLY OUT: Met iteration limit")
                    flagForContinue = True
                    break
                if n > 3 and flood_depth < 1.0:
                    n = 11  
                    flood_depth = 1.0
                    print("  Flood Depth below vertical accuracy limits of DEM. Q100 depth set to 1.0 m")

                p = 0
                while Volume == 0.0:
                    if   p == 0:
                        pass
                    elif p > 3:
                        print("    ERROR - Unable to find depth that gives non-zero flood volume")
                        flood_depth = 1.0
                        Q_calc = 0.0
                        break  
                    else:
                        print(f"    CAUTION - Envoking Zero Volume Loop, step {p} D = {str(flood_depth)[:5]}")
                        flood_depth = flood_depth * 1.5
                        
                    env.extent = "MAXOF"
                    outCostDist = CostDistance(stream_segment, slope_pct_100, flood_depth)
                    outCostDist.save(flood_raster)
                    
                    arcpy.ddd.SurfaceVolume(flood_raster, file_loc, "ABOVE", 0)

                    # --- NATIVE FILE PARSING (No csv module required) ---
                    with open(file_loc, 'r') as FO:
                        header = [col.strip() for col in FO.readline().strip().split(',')]
                        data_row = [val.strip() for val in FO.readline().strip().split(',')]
                        
                        idx_area2d = header.index('Area_2D')
                        idx_area3d = header.index('Area_3D')
                        idx_vol = header.index('Volume')
                        
                        Area_2D = float(data_row[idx_area2d])
                        Area_3D = float(data_row[idx_area3d])
                        Volume = float(data_row[idx_vol])

                    p += 1
                
                flood_vol = (Area_2D * flood_depth) - Volume 
                xc_area = flood_vol / s_length
                wtd_perimeter = Area_3D / s_length
                hyd_radius = xc_area / wtd_perimeter
            
                Q_calc = (1 / mannings_n) * (hyd_radius**(0.66666666)) * xc_area * (slope**(0.5))
                Q_diff = abs((Q_est - Q_calc) / Q_est)

                Divisor = 2 if n < 3 else Divisor * 1.4
                Q_compare = ((Q_calc - Q_est) / Q_calc) 
                flood_depth_old = flood_depth   
                flood_depth = ((1 + (Q_compare / -Divisor)) * flood_depth_old)     
                    
                print(f'    Loop {n} : Q= {Q_calc:.6f} d= {flood_depth_old:.6f} d_new= {flood_depth:.6f}')

                if (flood_depth / flood_depth_old) > 3.0:
                    flood_depth_temp = flood_depth
                    flood_depth = (flood_depth_temp**(0.5))
                    print(f'    ADJUSTED: New depth {str(flood_depth_temp)[:5]} too great, adjusted to {str(flood_depth)[:5]}')

                elif (flood_depth / flood_depth_old) < 0.3:
                    flood_depth_temp = flood_depth
                    flood_depth = flood_depth_temp**(2.0)
                    print(f'    ADJUSTED: New depth {str(flood_depth_temp)[:5]} too shallow, adjusted to {str(flood_depth)[:5]}')
                    
                n += 1

            if flood_depth_old < 1.0:
                print("    NOTICE: Q100 convergance on depth below vertical tolerance of DEM. depth(Q100) set to 1.0m")
                flood_depth = 1.0
                flood_depth_old = 1.0
                
                if arcpy.Exists(flood_raster):
                    arcpy.management.Delete(flood_raster)
                
                outCostDist = CostDistance(stream_segment, slope_pct_100, flood_depth)
                outCostDist.save(flood_raster)
                
                arcpy.ddd.SurfaceVolume(flood_raster, file_loc, "ABOVE", 0)

                # --- NATIVE FILE PARSING (No csv module required) ---
                with open(file_loc, 'r') as FO:
                    header = [col.strip() for col in FO.readline().strip().split(',')]
                    data_row = [val.strip() for val in FO.readline().strip().split(',')]
                    
                    idx_area2d = header.index('Area_2D')
                    idx_area3d = header.index('Area_3D')
                    idx_vol = header.index('Volume')
                    
                    Area_2D = float(data_row[idx_area2d])
                    Area_3D = float(data_row[idx_area3d])
                    Volume = float(data_row[idx_vol])

                flood_vol = (Area_2D * flood_depth) - Volume 
                xc_area = flood_vol / s_length
                wtd_perimeter = Area_3D / s_length        
                hyd_radius = xc_area / wtd_perimeter
                Q_calc = (1 / mannings_n) * (hyd_radius**(0.66666666)) * xc_area * (slope**(0.5))
                    
                print(f'    Loop {n} : Q= {Q_calc:.6f} d= {flood_depth:.6f}')

            print(f'    Final for {val_s} : Q_calc= {str(Q_calc)[:4]} ({str(Q_est)[:4]}), Q_diff= {str(Q_diff)[:5]}')

            vw_upper = os.path.join(temp_dir, 'vw_upper')
            outReclassUpper = Reclassify(flood_raster, "Value", RemapRange([[0.000000, 30.000000, 1]]), "NODATA")
            outReclassUpper.save(vw_upper)
            
            # ###########################################################################################
            
            print('L. Proportioanlly expand area greater than Q100 for BiS analysis.')

            UL_flood_ra = os.path.join(temp_dir, 'UL_flood_ra')
            UL_flood_1 = os.path.join(temp_dir, 'UL_flood_1')
            h_mult = 2.0    
            UL_Depth = flood_depth * h_mult
            
            if arcpy.Exists(UL_flood_ra):
                arcpy.management.Delete(UL_flood_ra)
            
            
            outCostDistUL = CostDistance(stream_segment, slope_pct_100, UL_Depth)
            outCostDistUL.save(UL_flood_ra)    

            outReclassUL = Reclassify(UL_flood_ra, "Value", RemapRange([[0.000000, 30.000000, 1]]), "NODATA")
            outReclassUL.save(UL_flood_1)

            # ################################################################
            
            print('M. Creating lower limit for BiS analysis using multiple of channel backfull width.')
            
            print('  Performing BiS analysis...')
            
            strm_block = os.path.join(temp_dir, 'strm_block')
            vw_ll = os.path.join(temp_dir, 'vw_ll.shp')
            vw_lower_nd = os.path.join(temp_dir, 'vw_lower_nd')
            buff_width = 0.0    
            BF_mult = 2.0   

            dataset = arcpy.Describe(outShapeFile)
            env.extent = dataset.extent

            outExtractStrm = ExtractByMask(strm_wdth, outShapeFile)
            outExtractStrm.save(strm_block)
            
            BF_widthResult = arcpy.management.GetRasterProperties(strm_block, "MEAN")
            
            BF_width = float(BF_widthResult.getOutput(0))                 

            buff_width = BF_mult * BF_width
            arcpy.analysis.Buffer(stream_segment, vw_ll, buff_width)
            arcpy.conversion.FeatureToRaster(vw_ll, 'ARCID', vw_lower_nd, tempCellSize)

            
            # ###############################################################
            
            print('N. Combine lower and upper limits of fluvial valley bottom.')
            
            vw_lower = os.path.join(temp_dir, 'vw_lower')
            vw_plus = os.path.join(temp_dir, 'vw_plus')
            vw_final = os.path.join(temp_dir, 'vw_final')
            
            outIsNull = IsNull(vw_lower_nd)
            outIsNull.save(vw_lower)
            
            outPlus = Plus(UL_flood_1, vw_lower)
            outPlus.save(vw_plus)
            
            outCon = Con(vw_plus, 1, "", 'Value = 2')
            outCon.save(vw_final)
            
            
            # ###############################################################
            
            print('O.Calculate BiS for each block.')
            
            time.sleep(20)
            
            #confirmed output on 11/24/2026
            curvature = os.path.join(temp_dir, 'curvature')
            #confirmed output on 11/24/2026
            BiS_surf = os.path.join(temp_dir, 'BiS_surf')
            #confirmed output on 11/24/2026
            BiS_final = os.path.join(temp_dir, 'BiS_final')
            #confirmed output on 11/24/2026
            BiS_uDepth = os.path.join(temp_dir, 'BiS_uDepth')
            #confirmed output on 11/24/2026
            BiS_btmR = os.path.join(temp_dir, 'BiS_btmR')
            #confirmed output on 11/24/2026
            BiS_1 = os.path.join(temp_dir, 'BiS_1')
            #confirmed output on 11/24/2026
            G_final_temp = os.path.join(temp_dir, 'G_final_temp.shp')
            
            
            HG_final = os.path.join(temp_dir, 'HG_final.shp')
            
            #confirmed output on 11/24/2026
            H_final = os.path.join(temp_dir, 'H_final.shp')
            #confirmed output on 11/24/2026
            G_final = os.path.join(temp_dir, 'G_final.shp')
            
            BiS_mult = 2.0      
            BiS_stat_name = 'MEAN' 

            outCurv = Curvature(outDEM)
            outCurv.save(curvature)
            
            outExtractBiS = ExtractByMask(curvature, vw_final)
            outExtractBiS.save(BiS_surf)

            BiS_Max = float(arcpy.management.GetRasterProperties(BiS_surf, "MAXIMUM").getOutput(0))
            BiS_Min = float(arcpy.management.GetRasterProperties(BiS_surf, "MINIMUM").getOutput(0))

            BiS_UL = ((BiS_Max - BiS_Min) * 0.20) + BiS_Min
            BiS_exp = f'Value < {BiS_UL}'
            
            outConBiS = Con(BiS_surf, 1, "", BiS_exp)
            outConBiS.save(BiS_final)
            
            outZonal = ZonalStatistics(BiS_final, "VALUE", UL_flood_ra, BiS_stat_name, "DATA")
            outZonal.save(BiS_uDepth)
            
            BiS_stat = float(arcpy.management.GetRasterProperties(BiS_uDepth, "MEAN").getOutput(0))

            if BiS_stat <= 1.0:
                BiS_stat = 1.0
            
            reclassifyRanges = RemapRange([[0.000000, 30.000000, 1]])
        
            # Flood block to final BiS_stat value, then reclass and convert to .shp
            outCostDistBiS = CostDistance(stream_segment, slope_pct_100, BiS_stat)
            
            #After 53 enumerations the code throws a 'cannot delete BiS_btmR error.  I am testing for, and delting this file as a test 12/7/2026 GBG
            if arcpy.Exists(BiS_btmR):
                arcpy.management.Delete(BiS_btmR)
                
            
            outCostDistBiS.save(BiS_btmR)
        
            outReclassBiS = Reclassify(BiS_btmR, "Value", reclassifyRanges, "DATA")
            outReclassBiS.save(BiS_1)
        
            arcpy.conversion.RasterToPolygon(BiS_1, G_final_temp, "NO_SIMPLIFY")
            arcpy.management.Dissolve(G_final_temp, G_final, inField)  # Geomorphic valley bottom
        
            # Convert Q100 to polygon and clip edges of BiS valley bottom
            arcpy.conversion.RasterToPolygon(vw_upper, H_final, "NO_SIMPLIFY")
            arcpy.analysis.Clip(G_final, H_final, HG_final)  # Hydro-Geo valley bottom
        
            # ##################################################################
            # Accurately calculate the three different valley bottom widths (HG, G, and H)
            block_minus = os.path.join(temp_dir, 'block_minus.shp')
            DistFromStr = os.path.join(temp_dir, 'DistFromStr')
        
            HG_final_line = os.path.join(temp_dir, 'HG_final_line.shp')
            HG_final_sep = os.path.join(temp_dir, 'HG_final_sep.shp')
            HG_final_sides = os.path.join(temp_dir, 'HG_final_sides.shp')
            HG_width_r = os.path.join(temp_dir, 'HG_width_r')
        
            H_final_line = os.path.join(temp_dir, 'H_final_line.shp')
            H_final_sides = os.path.join(temp_dir, 'H_final_sides.shp')
            H_final_sep = os.path.join(temp_dir, 'H_final_sep.shp')
            H_width_r = os.path.join(temp_dir, 'H_width_r')
        
            G_final_line = os.path.join(temp_dir, 'G_final_line.shp')
            G_final_sides = os.path.join(temp_dir, 'G_final_sides.shp')
            G_final_sep = os.path.join(temp_dir, 'G_final_sep.shp')
            G_width_r = os.path.join(temp_dir, 'G_width_r')
        
            # Back buffer the stream segment block
            arcpy.analysis.Buffer(outShapeFile, block_minus, "-5 Meters")
        
            # Create raster of distance from the stream
            outEucDist = EucDistance(stream_segment)
            outEucDist.save(DistFromStr)
        
            # Calculate average width for HG_final (HG Valley Bottom) 'edge' technique
            arcpy.management.PolygonToLine(HG_final, HG_final_line)
            arcpy.analysis.Clip(HG_final_line, block_minus, HG_final_sep)
            arcpy.management.Dissolve(HG_final_sep, HG_final_sides, "FID")
            outZonalHG = ZonalStatistics(HG_final_sides, "ID", DistFromStr, "MEAN", "DATA")
            outZonalHG.save(HG_width_r)
            hg_mean = float(arcpy.management.GetRasterProperties(HG_width_r, "MEAN").getOutput(0))
            HG_width = 2.0 * hg_mean
        
            # Calculate Valley/BF width ratio
            V_BF_ratio = HG_width / BF_width if BF_width != 0 else 0.0
        
            # Calculate average width for Q100 (Hydro Valley Bottom) 'edge' technique
            arcpy.management.PolygonToLine(H_final, H_final_line)
            arcpy.analysis.Clip(H_final_line, block_minus, H_final_sep)
            arcpy.management.Dissolve(H_final_sep, H_final_sides, "FID")
            outZonalH = ZonalStatistics(H_final_sides, "ID", DistFromStr, "MEAN", "DATA")
            outZonalH.save(H_width_r)
            h_mean = float(arcpy.management.GetRasterProperties(H_width_r, "MEAN").getOutput(0))
            Q100_width = 2.0 * h_mean
        
            # Calculate average width for BiS (Geomorphic Valley Bottom) 'edge' technique
            arcpy.management.PolygonToLine(G_final, G_final_line)
            arcpy.analysis.Clip(G_final_line, block_minus, G_final_sep)
            arcpy.management.Dissolve(G_final_sep, G_final_sides, "FID")
            outZonalG = ZonalStatistics(G_final_sides, "ID", DistFromStr, "MEAN", "DATA")
            outZonalG.save(G_width_r)
            g_mean = float(arcpy.management.GetRasterProperties(G_width_r, "MEAN").getOutput(0))
            BiS_width = 2.0 * g_mean
        
            print("    Finished - BiS analysis")
        
            # //////////////////////////////////////////////////////////////////////////
            # Summary of the following steps to classify the hillslope steepness for
            #     each valley block
            #   P. Buffer valley bottoms to determine areas of hillslopes to analyze
            #   Q. Cut hillslopes by extension lines
            #   R. Separate split hillslopes into right and left
            #   S. Analyze hillslope 'steepness'
        
            # ########################################################################
            # P. Buffer valley bottoms to determine areas of hillslopes to analyze
            print('  Classifying hill slopes...')
        
            hill_buff = os.path.join(temp_dir, 'hill_buff.shp')
            hill_noVB = os.path.join(temp_dir, 'hill_noVB.shp')
            hill_clip = os.path.join(temp_dir, 'hill_clip.shp')
        
            hill_buff_str = f"{hill_buff_dist} Meters"
        
            arcpy.analysis.Buffer(HG_final, hill_buff, hill_buff_str, "OUTSIDE_ONLY", "ROUND", "LIST", inField)
            arcpy.analysis.Erase(hill_buff, HG_final, hill_noVB)
            arcpy.analysis.Clip(hill_noVB, outShapeFile, hill_clip)
        
            # ############################################################################
            # Q. Cut hillslopes by extension lines
            print("    Building 1st order cutlines...")
        
            cutline = os.path.join(temp_dir, f'CL_{inBasename}{val_s}.shp')
            cut_clip = os.path.join(temp_dir, 'cut_clip.shp')
            cut_buff = os.path.join(temp_dir, 'cut_buff.shp')
            hill_union = os.path.join(temp_dir, 'hill_union.shp')
            hill_erase = os.path.join(temp_dir, 'hill_erase.shp')
            hill_split = os.path.join(temp_dir, 'hill_split.shp')
        
            if os.path.exists(cutline):
                arcpy.analysis.Clip(cutline, outShapeFile, cut_clip)
                arcpy.analysis.Buffer(cut_clip, cut_buff, "1 Meter")
                arcpy.analysis.Union([hill_clip, cut_buff], hill_union, "ONLY_FID")
                arcpy.management.MultipartToSinglepart(hill_union, hill_erase)
                arcpy.analysis.Erase(hill_erase, cut_buff, hill_split)
            else:
                arcpy.management.MultipartToSinglepart(hill_clip, hill_split)
        
            # #################################################################
            # R. Separate split hillslopes into right and left
            hill_right = os.path.join(temp_dir, 'hill_right.shp')
            hill_left = os.path.join(temp_dir, 'hill_left.shp')
        
            arcpy.management.AddField(hill_split, "Poly_Area", "DOUBLE")
            arcpy.management.CalculateField(hill_split, "Poly_Area", "!shape.area!", "PYTHON3")
        
            n_cat = int(arcpy.management.GetCount(hill_split).getOutput(0))
            print(f'    {n_cat} hillslope area(s), classifying steepness...')
        
            sorted_oids = []
            with arcpy.da.SearchCursor(hill_split, ["OID@", "Poly_Area"], sql_clause=(None, "ORDER BY Poly_Area DESC")) as cursor10:
                for row10 in cursor10:
                    sorted_oids.append(row10[0])
        
            # Largest hillslope area is always labeled "Right"
            if n_cat >= 1 and len(sorted_oids) >= 1:
                arcpy.analysis.Select(hill_split, hill_right, f"FID = {sorted_oids[0]}")
        
            # If more than one hillslope is present, the second is labeled "Left"
            if n_cat > 1 and len(sorted_oids) >= 2:
                arcpy.analysis.Select(hill_split, hill_left, f"FID = {sorted_oids[1]}")
            else:
                print(f"    CAUTION - Only one hillslope present for segment {val_s}")
        
            # ########################################################################
            # S. Analyze hillslope 'steepness'
            s = 0
            cat_right = 0
            cat_left = 0
            hill_sl_cat = None
        
            while s <= 1:
                if n_cat == 0:
                    print("    No hillslopes present")
                    side = "NA"
                elif s == 0:
                    hill_side = hill_right
                    side = "R"
                    hill_sl_cat = os.path.join(temp_dir, 'hill_R_cat.shp')
                elif n_cat > 1:
                    hill_side = hill_left
                    side = "L"
                    hill_sl_cat = os.path.join(temp_dir, 'hill_L_cat.shp')
                else:
                    break
        
                hill_sl_cl = os.path.join(temp_dir, 'hill_sl_cl')
                hill_sl_pct = os.path.join(temp_dir, 'hill_sl_pct')
                hill_sl_sh = os.path.join(temp_dir, 'hill_sl_sh.shp')
        
                class1plus = class1 + 0.0001
                class2plus = class2 + 0.0001
        
                if n_cat == 0:
                    report_stat = 99
                    break
                else:
                    outExtSlpSide = ExtractByMask(slope_pct_100, hill_side)
                    outExtSlpSide.save(hill_sl_pct)
        
                    slp_remap = RemapRange([
                                [0.00, class1, 1],
                                [class1plus, class2, 2],
                                [class2plus, 1000.0, 3]
                            ])
                    outReclassSlp = Reclassify(hill_sl_pct, "Value", slp_remap, "NODATA")
                    outReclassSlp.save(hill_sl_cl)
        
                    arcpy.conversion.RasterToPolygon(hill_sl_cl, hill_sl_sh, "NO_SIMPLIFY")
                    arcpy.management.Dissolve(hill_sl_sh, hill_sl_cat, "GRIDCODE")
        
                    # Associate hillslopes with current segment, side, and area
                    arcpy.management.AddField(hill_sl_cat, "ARCID", "SHORT")
                    arcpy.management.CalculateField(hill_sl_cat, "ARCID", int(val), "PYTHON3")
        
                    arcpy.management.AddField(hill_sl_cat, "R_OR_L", "TEXT", field_length=5)
                    arcpy.management.CalculateField(hill_sl_cat, "R_OR_L", f"'{side}'", "PYTHON3")
        
                    arcpy.management.AddField(hill_sl_cat, "Poly_Area", "DOUBLE")
                    arcpy.management.CalculateField(hill_sl_cat, "Poly_Area", "!shape.area!", "PYTHON3")
        
                    area1 = 0.0
                    area2 = 0.0
                    area3 = 0.0
        
                    with arcpy.da.SearchCursor(hill_sl_cat, ["Poly_Area", "GRIDCODE"]) as cursor4:
                        for row4 in cursor4:
                            p_area = float(row4[0] or 0.0)
                            grid = row4[1]
                            if grid == 1:
                                area1 = p_area
                            elif grid == 2:
                                area2 = p_area
                            elif grid == 3:
                                area3 = p_area
                            else:
                                print("    Incorrect slope class reported")
        
                    area_tot = area1 + area2 + area3
                    if area_tot > 0:
                        prop1 = area1 / area_tot
                        prop2 = area2 / area_tot
                        prop3 = area3 / area_tot
                    else:
                        prop1 = prop2 = prop3 = 0.0
        
                    print(f'    area1 {side} {str(area1)[:9]} {str(prop1)[:5]}')
                    print(f'    area2 {side} {str(area2)[:9]} {str(prop2)[:5]}')
                    print(f'    area3 {side} {str(area3)[:9]} {str(prop3)[:5]}')
                    print(f'    Total {side} {str(area_tot)[:9]} {str(prop1 + prop2 + prop3)[:5]}')
        
                    thresh1 = 0.75  # Upper hillslope threshold
                    thresh3 = 0.25  # Lower hillslope threshold
        
                    if prop1 >= thresh1:
                        report_stat = 1
                    elif prop3 >= thresh3:
                        report_stat = 3
                    else:
                        report_stat = 2
        
                    arcpy.management.AddField(hill_sl_cat, "HS_Cat", "SHORT")
                    arcpy.management.CalculateField(hill_sl_cat, "HS_Cat", int(report_stat), "PYTHON3")
        
                    if s == 0:
                        cat_right = report_stat
                        print(f"    cat_right {cat_right}")
                    elif n_cat > 1:
                        cat_left = report_stat
                        print(f"    cat_left {cat_left}")
                    else:
                        cat_left = 0  # Indicates only a single hillslope was present
        
                    s += 1
        
            # #############################################################################
            # T. Calculate hillslope coupling statistic
            sideR = 1
            sideL = 1
        
            if cat_right == 1:
                sideR = 0
            elif cat_left == 1:
                sideL = 0
            elif cat_left == 0:
                sideL = sideR
        
            denom = HG_width - BF_width
            coup_stat = ((sideR + sideL) * debris_RO) / denom if denom != 0 else 0.0
            print(f"    Hillslope coupling statistic = {str(coup_stat)[:4]}")
        
            # #############################################################################
            # U. Calculate Valley Classification
            valley_class = 0
            valley_name = "UNC"
        
            slope_class = slope_class_dict.get(val_s, 0)
            if slope_class == 3:
                if coup_stat >= 0.75:
                    valley_class = 1  # High energy coupled
                    valley_name = "HEC"
                else:
                    valley_class = 2  # High energy open
                    valley_name = "HEO"
            elif slope_class == 2:
                if V_BF_ratio <= 7:
                    valley_class = 3  # Moderate energy confined
                    valley_name = "MEC"
                else:
                    valley_class = 4  # Medium energy open
                    valley_name = "MEO"
            elif slope_class == 1:
                valley_class = 8  # Low energy floodplain
                valley_name = "LEF"
            else:
                print("  ERROR - Incorrect slope classification!")
        
            if V_BF_ratio < 3 and cat_right == 3 and cat_left == 3:
                valley_class = 5  # Canyon
                valley_name = "CAN"
            elif V_BF_ratio >= 3 and cat_right == 3 and cat_left == 3:
                valley_class = 6  # Gorge
                valley_name = "GOR"
            elif slope_class < 3 and HG_width >= 100 and elev_min > glacial_min_elev:
                valley_class = 7  # Glacial
                valley_name = "GLA"
        
            print(f'  FINAL Valley Classification # {valley_class}, {valley_name}')
        
            # ########################################################################
            # V. Build output shapefiles of all valley bottoms
            print('  Building output Shapefiles for Valley Bottoms')
            dataset = arcpy.Describe(inDEM)
            env.extent = dataset.extent
        
            # ________________________________________________________________
            # HYDRO-GEO (BiS clipped by Q100)

            existing_fields_hg = [f.name for f in arcpy.ListFields(HG_final)]
            drop_hg = [fn for fn in ["Id", "ID", "GRIDCODE"] if fn in existing_fields_hg]
            if drop_hg:
                arcpy.management.DeleteField(HG_final, drop_hg)
    
            hg_fields_vals = [
                        ("ARCID", "SHORT", int(val)),
                        ("S_Length", "LONG", float(s_length_dict[val_s])),
                        ("BF_Width", "FLOAT", float(BF_width)),
                        ("Grad_Mean", "FLOAT", float(slope)),
                        ("HG_V_Width", "FLOAT", float(HG_width)),
                        ("V_BF_Ratio", "FLOAT", float(V_BF_ratio)),
                        ("Coupling", "FLOAT", float(coup_stat)),
                        ("HS_L_Cat", "SHORT", int(cat_left)),
                        ("HS_R_Cat", "SHORT", int(cat_right)),
                        ("Min_Elev", "SHORT", int(round(elev_min))),
                        ("Slope_Cl", "SHORT", int(slope_class or 0)),
                        ("Val_Class", "SHORT", int(valley_class)),
                    ]
            for fname, ftype, fval in hg_fields_vals:
                arcpy.management.AddField(HG_final, fname, ftype)
                arcpy.management.CalculateField(HG_final, fname, fval, "PYTHON3")
    
            arcpy.management.AddField(HG_final, "Val_Cl_Abv", "TEXT", field_length=5)
            arcpy.management.CalculateField(HG_final, "Val_Cl_Abv", f"'{valley_name}'", "PYTHON3")
       
        
            # ________________________________________________________________
            # HYDRO (Q100)
            
            existing_fields_h = [f.name for f in arcpy.ListFields(H_final)]
            drop_h = [fn for fn in ["Id", "ID", "GRIDCODE"] if fn in existing_fields_h]
            if drop_h:
                arcpy.management.DeleteField(H_final, drop_h)
    
            h_fields_vals = [
                        ("ARCID", "SHORT", int(val)),
                        ("S_Length", "LONG", float(s_length_dict[val_s])),
                        ("BF_Width", "FLOAT", float(BF_width)),
                        ("Grad_Mean", "FLOAT", float(slope)),
                        ("XC_Area", "FLOAT", float(xc_area)),
                        ("Hyd_Radius", "FLOAT", float(hyd_radius)),
                        ("Q100_calc", "FLOAT", float(Q_calc)),
                        ("Depth_Q100", "FLOAT", float(flood_depth_old)),
                        ("Width_Q100", "FLOAT", float(Q100_width)),
                    ]
            for fname, ftype, fval in h_fields_vals:
                arcpy.management.AddField(H_final, fname, ftype)
                arcpy.management.CalculateField(H_final, fname, fval, "PYTHON3")
            
            # ________________________________________________________________
            # GEOMORPHOLOGIC (BiS)
            existing_fields_g = [f.name for f in arcpy.ListFields(G_final)]
            drop_g = [fn for fn in ["Id", "ID", "GRIDCODE"] if fn in existing_fields_g]
            if drop_g:
                arcpy.management.DeleteField(G_final, drop_g)
        
            g_fields_vals = [
                        ("ARCID", "SHORT", int(val)),
                        ("S_Length", "LONG", float(s_length_dict[val_s])),
                        ("Depth_BiS", "FLOAT", float(BiS_stat)),
                        ("Width_BiS", "FLOAT", float(BiS_width)),
                    ]
            for fname, ftype, fval in g_fields_vals:
                arcpy.management.AddField(G_final, fname, ftype)
                arcpy.management.CalculateField(G_final, fname, fval, "PYTHON3")
        
            # ________________________________________________________________
            # Append outputs into single shapefiles
            VB_HydGeo = os.path.join(userworkspace, 'ValleyBottom_HydroGeo.shp')
            
            if m == 0:
                arcpy.management.CopyFeatures(HG_final, VB_HydGeo)
            else:
                arcpy.management.Append(HG_final, VB_HydGeo, "NO_TEST")
           
        
            VB_Hyd = os.path.join(userworkspace, 'ValleyBottom_Hydro_Q100.shp')
            
            if m == 0:
                arcpy.management.CopyFeatures(H_final, VB_Hyd)
            else:
                arcpy.management.Append(H_final, VB_Hyd, "NO_TEST")
           
        
            VB_Geo = os.path.join(userworkspace, 'ValleyBottom_Geo_BiS.shp')
            
            if m == 0:
                arcpy.management.CopyFeatures(G_final, VB_Geo)
            else:
                arcpy.management.Append(G_final, VB_Geo, "NO_TEST")
            
            print('    Finished appending to Valley Bottoms')
        
            HS_cat = os.path.join(userworkspace, 'Hillslope_categories.shp')
            
            hill_r_cat = os.path.join(temp_dir, 'hill_R_cat.shp')
            hill_l_cat = os.path.join(temp_dir, 'hill_L_cat.shp')
            if m == 0:
                if arcpy.Exists(hill_r_cat):
                    arcpy.management.CopyFeatures(hill_r_cat, HS_cat)
                if n_cat > 1 and arcpy.Exists(hill_l_cat):
                    arcpy.management.Append(hill_l_cat, HS_cat, "NO_TEST")
            else:
                if arcpy.Exists(hill_r_cat):
                    arcpy.management.Append(hill_r_cat, HS_cat, "NO_TEST")
                if n_cat > 1 and arcpy.Exists(hill_l_cat):
                    arcpy.management.Append(hill_l_cat, HS_cat, "NO_TEST")
           
            print('    Finished appending to Hillslopes')
        
            m += 1
            d += 1
        
            ## ##############################################################################################
            ## Calculate Time Elapsed in Model
            #nowtime = datetime.now()
            #diff = nowtime - thentime
            #sec_per_seg = int(diff.total_seconds() / m) if m > 0 else 0
            #print(f'Model run time {str(diff)[:-7]} for {m} segments, ({sec_per_seg} sec per segment)')
            #print('__________________________________________________________________ ')
    print('finished without error!')

                
except:
    tb = sys.exc_info()[2]
    tbinfo = traceback.format_tb(tb)[0]
    print ("PYTHON ERRORS:\nTraceback info:\n" + tbinfo + "\nError Info:\n" + str(sys.exc_info()[1]))
