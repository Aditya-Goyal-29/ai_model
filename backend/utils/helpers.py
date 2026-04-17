def draw_box(frame,loc,name):
    top,right,bottom,left=loc

    import cv2
    cv2.rectangle(frame,(left,top),(right,bottom),(0,255,0),2)
    cv2.putText(frame,name,(left,top-10),
                cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,255,0),2)