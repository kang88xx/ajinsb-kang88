/**
 * Swiper 4.0.7
 * Most modern mobile touch slider and framework with hardware accelerated transitions
 * http://www.idangero.us/swiper/
 *
 * Copyright 2014-2017 Vladimir Kharlampidi
 *
 * Released under the MIT License
 *
 * Released on: November 28, 2017
 */

/* Initialize Swiper */
var galleryThumbs = new Swiper('.proView_con .gallery-thumbs', {
	spaceBetween: 0,
	slidesPerView: 1,
	freeMode: true,
	watchSlidesVisibility: true,
	watchSlidesProgress: true,
});


var galleryTop = new Swiper('.proView_con .gallery-top', {
	spaceBetween: 0,
	autoplay: {
		delay: 4000, // 1000 �� 1���Դϴ�. 4���Ŀ� ���������� �Ѿ�ϴ�.
		disableOnInteraction: false,
	},
	loop:true,
	navigation: {
		nextEl: '.proView_con .swiper-button-next',
		prevEl: '.proView_con .swiper-button-prev',
	},
	thumbs: {
		swiper: galleryThumbs
	}
});
	
$(".proView_con" ).mouseover(function(){
	$(".proView_con .swiper-button-next").show();
	$(".proView_con .swiper-button-prev").show();
});
$(".proView_con" ).mouseleave(function(){
	$(".proView_con .swiper-button-next").hide();
	$(".proView_con .swiper-button-prev").hide();
});
